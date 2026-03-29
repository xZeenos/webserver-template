import django
from django.conf import settings


def pytest_configure(config):
    """Load testing settings before any tests run."""
    import os
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.testing")
