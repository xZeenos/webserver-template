import multiprocessing
import os

bind = "unix:/sockdir/app.sock"

# For async (uvicorn) workers: use fewer workers than sync
# Recommended: (CPU count * 2) + 1 for sync, (CPU count + 1) for async
workers = int(os.environ.get("GUNICORN_WORKERS", multiprocessing.cpu_count() + 1))
worker_class = "uvicorn.workers.UvicornWorker"

timeout = 120
keepalive = 5
graceful_timeout = 30

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'
