# -*- coding: utf-8 -*-
"""
queue_worker.py — Request queue with single-worker throttling
Prevents bursts of simultaneous requests from triggering provider rate limits.
All LLM calls go through this queue instead of firing directly.
"""
import time, threading, queue, logging, uuid

logger = logging.getLogger("Queue")

# Minimum gap between consecutive LLM calls (seconds) — tune based on provider limits
MIN_CALL_INTERVAL = 0.5

_request_queue = queue.Queue()
_results = {}          # request_id -> result dict (or None while pending)
_results_lock = threading.Lock()
_last_call_time = [0]  # mutable container for closure access


def _worker_loop():
    """Single worker thread processes the queue sequentially with throttling."""
    while True:
        request_id, fn, args, kwargs = _request_queue.get()
        try:
            # Throttle: ensure minimum gap since last call
            elapsed = time.time() - _last_call_time[0]
            if elapsed < MIN_CALL_INTERVAL:
                time.sleep(MIN_CALL_INTERVAL - elapsed)

            result = fn(*args, **kwargs)
            _last_call_time[0] = time.time()

            with _results_lock:
                _results[request_id] = {"status": "done", "result": result, "error": None}

        except Exception as e:
            logger.error(f"[Queue] Job {request_id} failed: {e}")
            with _results_lock:
                _results[request_id] = {"status": "error", "result": None, "error": str(e)}
        finally:
            _request_queue.task_done()


_worker_thread = threading.Thread(target=_worker_loop, daemon=True)
_worker_thread.start()


def enqueue(fn, *args, **kwargs) -> str:
    """Add a job to the queue. Returns a request_id to poll for the result."""
    request_id = uuid.uuid4().hex
    with _results_lock:
        _results[request_id] = {"status": "pending", "result": None, "error": None}
    _request_queue.put((request_id, fn, args, kwargs))
    return request_id


def get_result(request_id: str, timeout: float = None) -> dict:
    """
    Poll/wait for a queued job to complete.
    timeout=None blocks until done (use for synchronous Flask routes).
    timeout=0 returns immediately with current status (for async polling).
    """
    if timeout == 0:
        with _results_lock:
            return _results.get(request_id, {"status": "not_found", "result": None, "error": None})

    start = time.time()
    poll_interval = 0.1
    max_wait = timeout or 600  # default 10 min safety cap even when "blocking"

    while time.time() - start < max_wait:
        with _results_lock:
            entry = _results.get(request_id)
        if entry and entry["status"] != "pending":
            return entry
        time.sleep(poll_interval)

    return {"status": "timeout", "result": None, "error": "Queue processing timed out"}


def run_sync(fn, *args, timeout: float = 90, **kwargs):
    """
    Convenience wrapper: enqueue + block until done.
    Use this in place of calling fn(*args, **kwargs) directly anywhere
    that talks to an LLM provider.
    """
    request_id = enqueue(fn, *args, **kwargs)
    result = get_result(request_id, timeout=timeout)

    if result["status"] == "done":
        return result["result"]
    elif result["status"] == "error":
        raise Exception(result["error"])
    else:
        raise TimeoutError(f"Queue job {request_id} did not complete: {result['status']}")


def queue_depth() -> int:
    """For monitoring — how many jobs are waiting."""
    return _request_queue.qsize()
