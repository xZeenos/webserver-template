import time

import structlog

logger = structlog.get_logger(__name__)


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.perf_counter()
        response = self.get_response(request)
        duration_ms = round((time.perf_counter() - start) * 1000)

        # Skip health check noise in logs
        if request.path != "/api/v1/health/":
            logger.info(
                "request",
                method=request.method,
                path=request.path,
                status=response.status_code,
                duration_ms=duration_ms,
                ip=request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR"),
            )

        return response
