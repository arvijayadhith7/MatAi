# -*- coding: utf-8 -*-
"""
provider_health.py — Provider health tracking + rotation + backoff
Tracks which LLM providers are currently rate-limited or down.
Skips known-bad providers instead of wasting a call discovering they're down.
"""
import time, logging, random
from collections import defaultdict

logger = logging.getLogger("ProviderHealth")

# provider_name -> {"status": "healthy"|"limited"|"down", "retry_after": timestamp, "fail_count": int}
_PROVIDER_STATE = defaultdict(lambda: {"status": "healthy", "retry_after": 0, "fail_count": 0})

# Base order — can be rotated based on health
DEFAULT_PROVIDER_ORDER = ["openrouter", "groq", "nvidia"]


def is_available(provider: str) -> bool:
    """Check if a provider is currently usable (not in backoff)."""
    state = _PROVIDER_STATE[provider]
    if state["status"] == "down":
        return False
    if state["status"] == "limited" and time.time() < state["retry_after"]:
        return False
    return True


def mark_success(provider: str) -> None:
    """Reset failure tracking on success."""
    _PROVIDER_STATE[provider] = {"status": "healthy", "retry_after": 0, "fail_count": 0}


def mark_rate_limited(provider: str, retry_after_seconds: float = None) -> None:
    """
    Mark provider as rate-limited.
    Uses Retry-After header value if provided, else exponential backoff.
    """
    state = _PROVIDER_STATE[provider]
    state["fail_count"] += 1

    if retry_after_seconds is not None:
        wait = retry_after_seconds
    else:
        # Exponential backoff: 2^fail_count seconds, capped at 5 minutes, with jitter
        wait = min(2 ** state["fail_count"], 300) + random.uniform(0, 2)

    state["status"] = "limited"
    state["retry_after"] = time.time() + wait
    logger.warning(f"[Health] {provider} rate-limited, backing off {wait:.1f}s (fail_count={state['fail_count']})")


def mark_down(provider: str, duration_seconds: float = 600) -> None:
    """Mark provider as down for an extended period (e.g. auth failure, 5xx errors)."""
    state = _PROVIDER_STATE[provider]
    state["status"] = "down"
    state["retry_after"] = time.time() + duration_seconds
    state["fail_count"] += 1
    logger.error(f"[Health] {provider} marked DOWN for {duration_seconds}s")


def get_ordered_providers(preferred_order: list = None) -> list:
    """
    Return providers ordered by health — available providers first,
    sorted by fewest recent failures. Unavailable providers go last (still
    included as last-resort).
    """
    order = preferred_order or DEFAULT_PROVIDER_ORDER
    available = [p for p in order if is_available(p)]
    unavailable = [p for p in order if not is_available(p)]

    # Sort available by fail_count (healthiest first)
    available.sort(key=lambda p: _PROVIDER_STATE[p]["fail_count"])

    # Recheck unavailable in case backoff just expired
    still_down = []
    for p in unavailable:
        if is_available(p):
            available.append(p)
        else:
            still_down.append(p)

    return available + still_down  # always return all providers, just reordered


def get_health_report() -> dict:
    """For monitoring/debugging endpoints."""
    report = {}
    now = time.time()
    for provider, state in _PROVIDER_STATE.items():
        wait_remaining = max(0, state["retry_after"] - now)
        report[provider] = {
            "status": state["status"],
            "available": is_available(provider),
            "fail_count": state["fail_count"],
            "wait_remaining_seconds": round(wait_remaining, 1),
        }
    return report


def reset_provider(provider: str) -> None:
    """Manual reset, e.g. after fixing API key."""
    _PROVIDER_STATE[provider] = {"status": "healthy", "retry_after": 0, "fail_count": 0}
