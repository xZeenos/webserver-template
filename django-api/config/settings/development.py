import os

from .base import *  # noqa: F401, F403

DEBUG = True
ALLOWED_HOSTS = ["*"]

# Relaxed CORS for local development
CORS_ALLOW_ALL_ORIGINS = True

# Use console email backend in development
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Show full SQL query errors
DATABASES["default"]["OPTIONS"] = {  # noqa: F405
    "options": "-c default_transaction_isolation=read committed"
}

# Load .env file if present (for local dev without Infisical)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass
