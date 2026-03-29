from django.db import connection
from django.core.cache import cache
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        db_status = "ok"
        redis_status = "ok"

        try:
            connection.ensure_connection()
        except Exception:
            db_status = "error"

        try:
            cache.set("_health", "1", timeout=5)
            cache.get("_health")
        except Exception:
            redis_status = "error"

        overall = "ok" if db_status == "ok" and redis_status == "ok" else "error"
        status_code = 200 if overall == "ok" else 503

        return Response(
            {"status": overall, "db": db_status, "redis": redis_status},
            status=status_code,
        )
