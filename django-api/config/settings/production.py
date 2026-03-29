import os

from .base import *  # noqa: F401, F403

DEBUG = False

# Set from environment — replace with your domain(s)
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "example.com,www.example.com").split(",")

# HTTPS security headers (Nginx also sets these, but belt-and-suspenders)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = False  # Nginx handles SSL redirect
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True

# Restrict CORS to your domain
CORS_ALLOWED_ORIGINS = [
    "https://example.com",
    "https://www.example.com",
]
