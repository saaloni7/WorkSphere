"""Structured request logging middleware."""
import time
import uuid

from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration = (time.perf_counter() - start) * 1000
            logger.exception(
                f"req={request_id} {request.method} {request.url.path} -> 500 ({duration:.1f}ms)"
            )
            raise
        duration = (time.perf_counter() - start) * 1000
        logger.info(
            f"req={request_id} {request.method} {request.url.path} -> {response.status_code} ({duration:.1f}ms)"
        )
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-MS"] = f"{duration:.1f}"
        return response
