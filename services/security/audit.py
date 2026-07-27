import time
import threading
import logging
from typing import List, Dict, Any

logger = logging.getLogger("SecurityAudit")

_audit_lock = threading.Lock()
_security_events: List[Dict[str, Any]] = []
_MAX_AUDIT_LOGS = 1000

def log_security_event(event_type: str, message: str, metadata: Dict[str, Any] = None) -> None:
    """Logs a security-relevant event to in-memory audit store and logger."""
    event = {
        "timestamp": time.time(),
        "event_type": event_type,
        "message": message,
        "metadata": metadata or {}
    }
    logger.info(f"[SECURITY EVENT] [{event_type}] {message}")
    
    with _audit_lock:
        _security_events.append(event)
        if len(_security_events) > _MAX_AUDIT_LOGS:
            _security_events.pop(0)


def get_security_audit_summary() -> Dict[str, Any]:
    """Returns real-time security audit metrics and event history summary."""
    with _audit_lock:
        events_copy = list(_security_events)
        
    counts: Dict[str, int] = {}
    for ev in events_copy:
        etype = ev["event_type"]
        counts[etype] = counts.get(etype, 0) + 1
        
    return {
        "status": "secure",
        "total_events_logged": len(events_copy),
        "event_counts": counts,
        "recent_events": events_copy[-10:] if events_copy else []
    }
