# -*- coding: utf-8 -*-
"""
cache.py — Question-level caching
Same question (after normalization) → instant cached response, zero API calls.
Falls back to in-memory dict if Redis is not available.
"""
import os, json, hashlib, time, logging, re

logger = logging.getLogger("Cache")

# ── Try Redis, fall back to in-memory ──────────────────────────────────────────
_USE_REDIS = False
_redis_client = None

try:
    import redis
    redis_url = os.getenv("REDIS_URL", "")
    if redis_url:
        _redis_client = redis.from_url(redis_url, decode_responses=True)
        _redis_client.ping()
        _USE_REDIS = True
        logger.info("[Cache] Using Redis backend")
except Exception as e:
    logger.info(f"[Cache] Redis unavailable ({e}), using in-memory cache")

_MEMORY_CACHE = {}  # hash -> {"data": {...}, "expires_at": timestamp}

CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", str(60 * 60 * 24 * 30)))  # 30 days default


def normalize_question(question: str) -> str:
    """
    Normalize question text so trivial variations hit the same cache entry.
    "Solve  2x+5=15" and "solve 2x + 5 = 15?" → same hash
    """
    q = question.lower().strip()
    q = re.sub(r"[?!.]+$", "", q)           # strip trailing punctuation
    q = re.sub(r"\s+", " ", q)              # collapse whitespace
    q = re.sub(r"[^\w\s\+\-\*\/\^\=\(\)\.\,]", "", q)  # strip stray symbols, keep math chars
    return q.strip()


def question_hash(question: str) -> str:
    """SHA-256 hash of the normalized question."""
    normalized = normalize_question(question)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def get_cached(question: str) -> dict | None:
    """Return cached result dict, or None if not cached / expired."""
    key = f"matai:q:{question_hash(question)}"

    if _USE_REDIS:
        try:
            raw = _redis_client.get(key)
            if raw:
                logger.info(f"[Cache] HIT (redis) for: {question[:50]}")
                return json.loads(raw)
        except Exception as e:
            logger.warning(f"[Cache] Redis get failed: {e}")
        return None

    # In-memory fallback
    entry = _MEMORY_CACHE.get(key)
    if entry and entry["expires_at"] > time.time():
        logger.info(f"[Cache] HIT (memory) for: {question[:50]}")
        return entry["data"]
    if entry:
        del _MEMORY_CACHE[key]  # expired
    return None


def set_cached(question: str, data: dict, ttl: int = None) -> None:
    """Store result in cache."""
    key = f"matai:q:{question_hash(question)}"
    ttl = ttl or CACHE_TTL_SECONDS

    if _USE_REDIS:
        try:
            _redis_client.setex(key, ttl, json.dumps(data))
            logger.info(f"[Cache] SET (redis) for: {question[:50]}")
        except Exception as e:
            logger.warning(f"[Cache] Redis set failed: {e}")
        return

    _MEMORY_CACHE[key] = {"data": data, "expires_at": time.time() + ttl}
    logger.info(f"[Cache] SET (memory) for: {question[:50]}")

    # Prevent unbounded memory growth — evict oldest 20% when over 5000 entries
    if len(_MEMORY_CACHE) > 5000:
        sorted_keys = sorted(_MEMORY_CACHE.items(), key=lambda kv: kv[1]["expires_at"])
        evict_count = len(sorted_keys) // 5
        for k, _ in sorted_keys[:evict_count]:
            del _MEMORY_CACHE[k]
        logger.info(f"[Cache] Evicted {evict_count} oldest entries")


def get_lesson_cache_key(question: str) -> str:
    """Separate cache namespace for lesson JSON (used by HTML video stage)."""
    return f"matai:lesson:{question_hash(question)}"


def get_cached_lesson(question: str) -> dict | None:
    key = get_lesson_cache_key(question)
    if _USE_REDIS:
        try:
            raw = _redis_client.get(key)
            return json.loads(raw) if raw else None
        except Exception:
            return None
    entry = _MEMORY_CACHE.get(key)
    if entry and entry["expires_at"] > time.time():
        return entry["data"]
    return None


def set_cached_lesson(question: str, lesson_data: dict, ttl: int = None) -> None:
    key = get_lesson_cache_key(question)
    ttl = ttl or CACHE_TTL_SECONDS
    if _USE_REDIS:
        try:
            _redis_client.setex(key, ttl, json.dumps(lesson_data))
        except Exception as e:
            logger.warning(f"[Cache] Lesson set failed: {e}")
        return
    _MEMORY_CACHE[key] = {"data": lesson_data, "expires_at": time.time() + ttl}


def cache_stats() -> dict:
    """For monitoring/debugging."""
    if _USE_REDIS:
        try:
            info = _redis_client.info("keyspace")
            return {"backend": "redis", "info": info}
        except Exception:
            return {"backend": "redis", "info": "unavailable"}
    return {"backend": "memory", "entries": len(_MEMORY_CACHE)}
