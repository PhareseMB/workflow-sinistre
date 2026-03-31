import logging
logger = logging.getLogger("apps.audit")

class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            user = getattr(request, "user", None)
            if user and user.is_authenticated:
                x_forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
                ip = x_forwarded.split(",")[0] if x_forwarded else request.META.get("REMOTE_ADDR")
                logger.info(f"[{request.method}] {request.path} | User: {user.username} | IP: {ip} | Status: {response.status_code}")
        return response