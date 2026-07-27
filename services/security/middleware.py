import time
from typing import Dict, Tuple, List
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
import logging

logger = logging.getLogger("SecurityMiddleware")

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Adds HTTP security hardening headers to all response headers."""
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self' 'unsafe-inline' 'unsafe-eval' https: data:; "
            "img-src 'self' data: https: blob:; "
            "media-src 'self' blob: data:;"
        )
        return response


class RateLimitingMiddleware(BaseHTTPMiddleware):
    """
    In-memory rate limiter per IP address.
    Configurable limits per minute for general routes vs expensive computational routes.
    """
    def __init__(self, app, general_limit: int = 60, heavy_limit: int = 15, window_seconds: int = 60):
        super().__init__(app)
        self.general_limit = general_limit
        self.heavy_limit = heavy_limit
        self.window_seconds = window_seconds
        # Structure: ip -> list of timestamps
        self.client_requests: Dict[str, List[float]] = {}
        self.heavy_requests: Dict[str, List[float]] = {}

    def _clean_old_timestamps(self, timestamps: List[float], now: float) -> List[float]:
        return [ts for ts in timestamps if now - ts < self.window_seconds]

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        path = request.url.path

        # Determine limit type
        is_heavy = path.startswith("/solution")
        limit = self.heavy_limit if is_heavy else self.general_limit
        store = self.heavy_requests if is_heavy else self.client_requests

        # Clean timestamps
        history = self._clean_old_timestamps(store.get(client_ip, []), now)

        if len(history) >= limit:
            logger.warning(f"[RateLimiter] Rate limit exceeded for IP {client_ip} on path {path} ({len(history)}/{limit})")
            from services.security.audit import log_security_event
            log_security_event("RATE_LIMIT_EXCEEDED", f"IP {client_ip} exceeded limit on {path}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too Many Requests",
                    "detail": f"Rate limit exceeded. Please wait a minute before retrying."
                }
            )

        history.append(now)
        store[client_ip] = history

        return await call_next(request)


class PayloadSizeLimitMiddleware(BaseHTTPMiddleware):
    """Limits request payload size to prevent Denial of Service via huge requests."""
    def __init__(self, app, max_bytes: int = 1024 * 1024): # Default 1MB limit
        super().__init__(app)
        self.max_bytes = max_bytes

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method in ("POST", "PUT", "PATCH"):
            content_length = request.headers.get("content-length")
            if content_length:
                try:
                    length = int(content_length)
                    if length > self.max_bytes:
                        logger.warning(f"[PayloadLimiter] Rejected request with content-length {length} bytes")
                        return JSONResponse(
                            status_code=413,
                            content={"error": "Payload Too Large", "detail": f"Request exceeds maximum allowed size of {self.max_bytes} bytes."}
                        )
                except ValueError:
                    pass
        return await call_next(request)
