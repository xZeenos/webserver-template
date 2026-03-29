from django.conf import settings
from rest_framework.permissions import BasePermission


class AppApiKeyPermission(BasePermission):
    """
    Validates the App-Api-Key header against settings.APP_API_SECRET_KEY.
    Use on register and login endpoints to restrict API access to known clients.
    Set APP_API_SECRET_KEY in your environment (via Infisical or .env).
    """

    message = "Invalid or missing App-Api-Key header."

    def has_permission(self, request, view):
        key = request.headers.get("App-Api-Key")
        expected = getattr(settings, "APP_API_SECRET_KEY", None)
        if not key or not expected:
            return False
        return key == expected
