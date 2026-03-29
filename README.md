# Webserver Template

A production-ready, containerized full-stack web application template built with Django, PostgreSQL, Redis, and Nginx. Includes automated backups, CI/CD pipelines, JWT authentication, and secrets management out of the box.

## Table of Contents

- [Stack](#stack)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Getting Started](#getting-started)
  - [1. Clone and configure secrets](#1-clone-and-configure-secrets)
  - [2. Start development environment](#2-start-development-environment)
- [Project Structure](#project-structure)
- [Configuration Reference](#configuration-reference)
  - [Required secrets](#required-secrets)
  - [Optional secrets](#optional-secrets)
- [API Reference](#api-reference)
- [Frontend Integration](#frontend-integration)
- [Backups](#backups)
- [CI/CD](#cicd)
- [Production Deployment](#production-deployment)
- [Adapting This Template](#adapting-this-template)
- [Known Gotchas](#known-gotchas)

---

## Stack

| Layer | Technology |
|---|---|
| API | Python 3.12, Django 5.1, Django REST Framework |
| Auth | JWT via `djangorestframework-simplejwt` |
| Database | PostgreSQL 16 |
| Cache | Redis 8 |
| ASGI server | Gunicorn + Uvicorn workers |
| Web server / proxy | Nginx + Let's Encrypt (certbot) |
| Backup | Restic → Backblaze B2 |
| Secrets | Infisical |
| CI/CD | GitHub Actions |
| Linting | Ruff |
| Testing | Pytest + pytest-cov |
| Logging | Structlog (JSON) |

---

## Architecture

```
Internet
   │
   ▼
Nginx (80/443)
   ├── /            → Static frontend files (/usr/share/nginx/html)
   ├── /static/     → Django collected static files (1-year cache)
   ├── /api/        → Django API (via Unix socket)
   └── /admin/      → Django admin (via Unix socket)
          │
          ▼
   Django (Gunicorn + Uvicorn workers)
          ├── PostgreSQL
          └── Redis

Scheduler (cron)
   └── pg_dump → /backups volume

Restic (inotify watcher)
   └── /backups volume → Backblaze B2
```

Django and Nginx communicate over a shared Unix socket (`/sockdir/app.sock`), avoiding TCP overhead and keeping the API port unexposed.

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose v2
- [Infisical CLI](https://infisical.com/docs/cli/overview) (for secrets management)
- An [Infisical](https://infisical.com) project with `dev` and `prod` environments configured

---

## Getting Started

### 1. Clone and configure secrets

```bash
git clone <your-repo-url>
cd webserver-template
```

Log in to Infisical and create a project:

```bash
infisical login
infisical init   # link this directory to your Infisical project
```

Populate the required secrets (see [Configuration Reference](#configuration-reference)) in your Infisical project under the `dev` environment.

### 2. Start development environment

```bash
./dev-start.sh
```

This script:
1. Optionally restores the latest production database backup to your dev database
2. Starts all services via `docker compose -f docker-compose.dev.yml up -d`
3. Waits for services to become healthy
4. Prints access URLs and useful commands

Once running:

| Service | URL |
|---|---|
| API | http://localhost/api/v1/ |
| Django admin | http://localhost/admin/ |
| API docs (Swagger) | http://localhost/api/docs/ |
| OpenAPI schema | http://localhost/api/schema/ |
| PostgreSQL | localhost:5432 |
| Redis | localhost:6379 |

In development, ports 5432 and 6379 are exposed locally for direct database and cache access. In production they are not.

---

## Project Structure

```
webserver-template/
├── django-api/
│   ├── apps/
│   │   ├── authentication/     # Register, login, logout, JWT
│   │   └── accounts/           # Password reset, account deletion
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py         # Shared settings
│   │   │   ├── development.py  # Dev overrides (DEBUG=True, console email)
│   │   │   ├── production.py   # Prod overrides (HTTPS, HSTS)
│   │   │   └── testing.py      # Test overrides (fast hashers, dummy cache)
│   │   ├── urls.py
│   │   └── wsgi.py / asgi.py
│   ├── core/
│   │   ├── health.py           # /api/v1/health/ endpoint
│   │   ├── middleware.py       # Request logging middleware
│   │   ├── permissions.py      # App-Api-Key header validation
│   │   └── throttles.py        # Per-endpoint rate limits
│   ├── utils/
│   │   └── read_secrets.py     # Reads from env vars or secrets/ directory
│   ├── entrypoint.sh           # Runs migrations, collectstatic, starts Gunicorn
│   ├── gunicorn.conf.py
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── pytest.ini
├── frontend/                   # Placeholder — add your frontend here
├── nginx/
│   └── conf.d/
│       ├── app.conf            # Production (HTTPS, security headers)
│       └── dev.conf            # Development (HTTP only)
├── scheduler/                  # Alpine container running cron for daily pg_dump
├── restic/                     # Watches backup dir, uploads to B2 via Restic
├── db_init/
│   └── multiple-databases.sh  # Creates multiple PostgreSQL DBs on first start
├── db_restore/
│   └── restore-dev-db.sh      # Pulls latest Restic snapshot into dev DB
├── docker-compose.yml          # Base/production service definitions
├── docker-compose.dev.yml      # Development overrides
├── docker-compose.prod.yml     # Production overrides (certbot, log rotation)
├── dev-start.sh
├── deploy-prod.sh
├── ruff.toml
└── .github/workflows/
    ├── test.yml                # Lint + test on push/PR
    └── deploy.yml              # SSH deploy to production server
```

---

## Configuration Reference

All secrets are managed via Infisical. In development, they are injected by prefixing commands with `infisical run --env=dev --`. In production, the deploy script uses `infisical run --env=prod --`.

The `utils/read_secrets.py` utility reads each secret from its environment variable (uppercase name) or from a file at `secrets/<name>` as a fallback.

### Required secrets

#### Django

| Secret | Description |
|---|---|
| `DJANGO_SECRET_KEY` | Django `SECRET_KEY`. Generate with `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `APP_API_SECRET_KEY` | Key required in the `App-Api-Key` header on register/login endpoints |
| `JWT_SECRET_KEY` | Signing key for JWT tokens |

#### PostgreSQL

| Secret | Description |
|---|---|
| `POSTGRES_USER` | Database superuser name |
| `POSTGRES_PASSWORD` | Database superuser password |
| `POSTGRES_DB` | Primary database name |
| `POSTGRES_MULTIPLE_DATABASES` | Comma-separated list of additional databases to create on init (e.g. `myapp,myapp_dev`) |

#### Email (SMTP)

| Secret | Description |
|---|---|
| `SMTP_HOST` | SMTP server hostname |
| `SMTP_PORT` | SMTP port (465 for SSL, 587 for STARTTLS) |
| `SMTP_USER` | SMTP username |
| `SMTP_PASSWORD` | SMTP password |
| `EMAIL_FROM` | From address for outgoing emails |

#### Backups (Restic + Backblaze B2)

| Secret | Description |
|---|---|
| `B2_ACCOUNT_ID` | Backblaze B2 account ID |
| `B2_ACCOUNT_KEY` | Backblaze B2 application key |
| `RESTIC_REPOSITORY` | Restic repository path, e.g. `b2:my-bucket:/backups` |
| `RESTIC_PASSWORD` | Encryption password for Restic repository |

### Optional secrets

| Secret | Default | Description |
|---|---|---|
| `ALLOWED_HOSTS` | `example.com` | Space-separated list of allowed hostnames (production) |
| `CERTBOT_EMAIL` | — | Email for Let's Encrypt certificate registration |
| `GUNICORN_WORKERS` | `cpu_count + 1` | Number of Gunicorn worker processes |

---

## API Reference

Interactive docs are available at `/api/docs/` (Swagger UI) when running.

### Authentication endpoints (`/api/v1/auth/`)

All endpoints require the `App-Api-Key: <APP_API_SECRET_KEY>` header on register and login.

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/register/` | Api-Key | Create account, returns JWT tokens |
| `POST` | `/login/` | Api-Key | Authenticate, returns JWT tokens |
| `POST` | `/logout/` | Bearer JWT | Blacklist refresh token |
| `POST` | `/token/refresh/` | — | Exchange refresh token for new access token |
| `DELETE` | `/account/` | Bearer JWT | Immediately delete authenticated user |

### Account management endpoints (`/api/v1/account/`)

| Method | Path | Description |
|---|---|---|
| `POST` | `/password-reset/request/` | Send password reset email |
| `POST` | `/password-reset/confirm/` | Confirm reset with token + new password |
| `POST` | `/delete/request/` | Send account deletion confirmation email |
| `POST` | `/delete/confirm/` | Confirm account deletion with token |

### Other

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/v1/health/` | Returns `{"status": "ok"}` or `503` with failing checks |
| `GET` | `/api/schema/` | OpenAPI 3 schema (YAML) |
| `GET` | `/api/docs/` | Swagger UI |
| `GET` | `/admin/` | Django admin panel |

### Rate limits

| Endpoint group | Limit |
|---|---|
| `/register/` | 20 requests/minute |
| `/login/` | 10 requests/minute |
| All other authenticated | 100 requests/minute |
| All other anonymous | 100 requests/minute |

### JWT token lifetimes

| Token | Lifetime |
|---|---|
| Access token | 7 days |
| Refresh token | 30 days |

Refresh tokens rotate on use and are blacklisted on logout.

---

## Frontend Integration

The `frontend/` directory is currently a placeholder. To add a frontend:

1. Add your frontend project (e.g. Next.js, SvelteKit, Vue) inside `frontend/`.
2. Configure its build output to a `dist/` or `build/` subdirectory.
3. Update the Nginx config to copy the build output to `/usr/share/nginx/html`, or add a build stage to a `frontend/Dockerfile` that serves the files.
4. Add the frontend service to `docker-compose.yml` if it requires a build step.

The Nginx config already serves `/` from `/usr/share/nginx/html` and proxies `/api/` to Django, so no routing changes are needed for a typical SPA.

---

## Backups

Database backups run automatically every day at 03:00 (UTC) via the `scheduler` container:

1. `pg_dump` writes a timestamped SQL file to the shared `/backups` volume.
2. The `restic` container watches that directory with `inotifywait`. When a new file appears it runs `restic backup`, encrypting and uploading the snapshot to Backblaze B2.
3. Retention policy: **7 daily** and **4 weekly** snapshots are kept; older ones are pruned automatically.

### Restoring to development

To pull the latest production backup into your local dev database:

```bash
infisical run --env=dev -- ./db_restore/restore-dev-db.sh
```

This downloads the latest Restic snapshot, drops and recreates the dev database, and imports the dump. `dev-start.sh` offers to do this automatically on startup.

---

## CI/CD

### test.yml — runs on every push and pull request

1. Fetches secrets from Infisical using `INFISICAL_CLIENT_ID` / `INFISICAL_CLIENT_SECRET` GitHub secrets.
2. Starts the dev Docker Compose stack.
3. Runs Django migrations.
4. Lints with `ruff check apps/ config/ core/ utils/`.
5. Runs `pytest --cov=apps --cov-report=xml`.
6. Uploads coverage to Codecov.
7. Tears down containers.

### deploy.yml — triggers after test.yml succeeds on `main`

1. Can also be triggered manually via `workflow_dispatch` (type "deploy" to confirm).
2. SSHs into the production server using `PRODUCTION_SSH_KEY`.
3. Pulls the latest code and runs `deploy-prod.sh`.
4. Verifies the deployment by checking container health and the `/api/v1/health/` endpoint.

### Required GitHub Actions secrets

| Secret | Description |
|---|---|
| `INFISICAL_CLIENT_ID` | Infisical machine identity client ID |
| `INFISICAL_CLIENT_SECRET` | Infisical machine identity client secret |
| `INFISICAL_PROJECT_SLUG` | Infisical project slug |
| `PRODUCTION_SSH_KEY` | Private SSH key for the production server |
| `PRODUCTION_HOST` | Production server hostname or IP |
| `PRODUCTION_USER` | SSH user on the production server |
| `PRODUCTION_PATH` | Absolute path to the project on the production server |
| `REPO_TOKEN` | GitHub personal access token (for pulling code on server) |
| `REPO_URL` | Repository URL (used in SSH deploy step) |

---

## Production Deployment

### First-time server setup

1. Install Docker and Docker Compose on the server.
2. Install the Infisical CLI on the server.
3. Clone this repository to `PRODUCTION_PATH`.
4. Add the `PRODUCTION_SSH_KEY` public key to `~/.ssh/authorized_keys` on the server.
5. Populate the `prod` environment in Infisical with all required secrets.
6. Update the domain in `nginx/conf.d/app.conf` (replace `example.com`).
7. Update the `ALLOWED_HOSTS` secret to match your domain.
8. Update the deployment URL in `.github/workflows/deploy.yml`.

### Running a deploy manually

```bash
infisical run --env=prod -- ./deploy-prod.sh
```

`deploy-prod.sh` is idempotent and will:
1. Pull latest Docker base images.
2. Rebuild `django-api` and `cron-job` images from source (no cache).
3. Bring down old containers.
4. Start new containers and wait for them to become healthy.
5. Run a database connectivity check via Django.
6. Prune dangling images.

---

## Adapting This Template

When using this as a starting point for a new project, update the following:

### High-priority (required before first deployment)

- [ ] **Domain**: Replace `example.com` in `nginx/conf.d/app.conf` and `docker-compose.prod.yml`.
- [ ] **Secrets**: Populate all required secrets in Infisical for both `dev` and `prod` environments.
- [ ] **GitHub secrets**: Add all secrets listed in [CI/CD](#cicd) to your GitHub repository.
- [ ] **Deployment URL**: Update the `environment.url` in `.github/workflows/deploy.yml`.
- [ ] **Django apps**: Add your application logic under `django-api/apps/`. Register new apps in `config/settings/base.py`.

### Recommended customisations

- **Frontend**: Add your frontend project to `frontend/` and wire up the Nginx config or a dedicated container.
- **Additional databases**: Set `POSTGRES_MULTIPLE_DATABASES` if your app needs more than one database.
- **Email templates**: Customise the HTML email templates in `django-api/templates/email/`.
- **JWT lifetimes**: Adjust `ACCESS_TOKEN_LIFETIME` and `REFRESH_TOKEN_LIFETIME` in `config/settings/base.py` to match your security requirements.
- **Throttle rates**: Adjust rate limits in `core/throttles.py` and `config/settings/base.py`.
- **Backup schedule**: Edit `scheduler/backup/crontab` to change the backup frequency.
- **Backup retention**: Edit the `--keep-daily` / `--keep-weekly` flags in `restic/entrypoint.sh`.
- **CSP**: The Content Security Policy in `nginx/conf.d/app.conf` is strict by default. Loosen it if your frontend loads resources from third-party origins.

---

## Known Gotchas

These are rough edges to be aware of when setting up this template for the first time.

### Domain hardcoded in three places

`example.com` appears in:
- `nginx/conf.d/app.conf` — the Nginx server block and HSTS header
- `docker-compose.prod.yml` — the certbot environment variables
- `.github/workflows/deploy.yml` — the deployment environment URL

There is no single config variable that drives all three. When adapting the template, do a project-wide find-and-replace for `example.com` before your first deployment.

### `POSTGRES_MULTIPLE_DATABASES` silently does nothing if unset

`db_init/multiple-databases.sh` only runs when Docker initialises the database volume for the first time. If `POSTGRES_MULTIPLE_DATABASES` is not set in your secrets, no extra databases are created and no error is raised. If you need additional databases (e.g. a separate test database), set this secret before the first `docker compose up`, or delete the volume and recreate it.

### Frontend is a placeholder

`frontend/` contains only a `.gitkeep`. Nginx is configured to serve static files from `/usr/share/nginx/html`, but nothing puts files there yet. Until you add a frontend build, requests to `/` will return a 404 from Nginx. See [Frontend Integration](#frontend-integration) for how to wire one up.

### Secrets management requires Infisical

This template uses [Infisical](https://infisical.com) as its secrets manager rather than `.env` files. All `docker compose` and deploy commands are prefixed with `infisical run --env=<env> --`, which injects secrets as environment variables at runtime. There is intentionally no `.env.example` file — the Infisical project configuration is the source of truth.

To get started you need:
1. An Infisical account and a project with `dev` and `prod` environments.
2. The [Infisical CLI](https://infisical.com/docs/cli/overview) installed locally.
3. A machine identity (client ID + secret) configured in Infisical for use in GitHub Actions.

If you prefer a different secrets provider (AWS Secrets Manager, Vault, plain `.env` files), replace the `infisical run --env=<env> --` prefix in `dev-start.sh`, `deploy-prod.sh`, and `.github/workflows/` with your own injection mechanism. The application itself reads every secret via `utils/read_secrets.py`, which accepts both environment variables and files in a `secrets/` directory, so no Django code changes are required.
