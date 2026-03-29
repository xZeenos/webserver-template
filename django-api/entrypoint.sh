#!/bin/sh
# Ensure socket directory is writable by appuser
chown appuser:appgroup /sockdir 2>/dev/null || true
chown appuser:appgroup /tmp 2>/dev/null || true

# Run as appuser
exec gosu appuser sh -c "
    python manage.py migrate --noinput &&
    python manage.py collectstatic --noinput &&
    exec gunicorn config.asgi:application -c gunicorn.conf.py
"
