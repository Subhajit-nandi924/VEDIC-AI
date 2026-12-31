"""In-memory sliding-window rate limiter middleware."""
import time
from collections import defaultdict, deque
from typing import Deque, Dict
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, general_limit: int = 120, auth_limit: int = 25, window_seconds: int = 60):
        super().__init__(app)
        self.general_limit = general_limit
        self.auth_limit = auth_limit
        self.window_seconds = window_seconds
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if not path.startswith("/api/") or path == "/api/health":
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        is_auth = path.startswith("/api/auth/login") or path.startswith("/api/auth/register") or path.startswith("/api/auth/forgot-password")
        bucket = f"{client_ip}:{'auth' if is_auth else 'gen'}"
        limit = self.auth_limit if is_auth else self.general_limit

        now = time.monotonic()
        q = self._hits[bucket]
        while q and now - q[0] > self.window_seconds:
            q.popleft()
        if len(q) >= limit:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Too many requests. Please slow down and try again shortly."},
            )
        q.append(now)
        return await call_next(request)
