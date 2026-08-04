import logging
import time
import uuid

from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger("core.middleware")


class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        request.request_id = request_id
        request._log_start = time.perf_counter()
        return None

    def process_response(self, request, response):
        duration_ms = None
        start = getattr(request, "_log_start", None)
        if start is not None:
            duration_ms = (time.perf_counter() - start) * 1000

        request_id = getattr(request, "request_id", "-")
        user = getattr(request, "user", None)
        if user is not None and getattr(user, "is_authenticated", False):
            user_repr = str(user)
        else:
            user_repr = "anonymous"

        logger.info(
            "request_id=%s method=%s path=%s status=%s user=%s duration_ms=%.2f",
            request_id,
            request.method,
            request.path,
            response.status_code,
            user_repr,
            duration_ms if duration_ms is not None else -1,
        )
        response["X-Request-ID"] = request_id
        return response

    def process_exception(self, request, exception):
        if isinstance(exception, (PermissionDenied, Http404)):
            return None
        request_id = getattr(request, "request_id", "-")
        logger.exception(
            "Unhandled exception request_id=%s path=%s: %s",
            request_id,
            request.path,
            exception,
        )
        return None
