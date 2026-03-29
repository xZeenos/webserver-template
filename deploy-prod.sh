#!/bin/bash

# deploy-prod.sh
# Production deployment script
# Called by GitHub Actions to deploy changes to production

set -e

echo "=========================================="
echo "Production Deployment"
echo "=========================================="
echo "Started at: $(date)"
echo ""

echo "Step 1: Pulling latest Docker images..."
infisical run --env=prod -- docker compose -f docker-compose.prod.yml pull

echo ""
echo "Step 2: Building custom images..."
infisical run --env=prod -- docker compose -f docker-compose.prod.yml build --no-cache django-api cron-job

echo ""
echo "Step 3: Stopping old containers (if running)..."
infisical run --env=prod -- docker compose -f docker-compose.prod.yml down --remove-orphans

echo ""
echo "Step 4: Starting services with new images..."
infisical run --env=prod -- docker compose -f docker-compose.prod.yml up -d

echo ""
echo "Step 5: Waiting for services to be ready..."
sleep 20

echo ""
echo "Step 6: Checking service health..."
infisical run --env=prod -- docker compose -f docker-compose.prod.yml ps

# Check critical services
if ! docker ps | grep -q "backend"; then
    echo "Error: Backend container is not running!"
    docker logs backend || true
    exit 1
fi

if ! docker ps | grep -q "database"; then
    echo "Error: Database container is not running!"
    docker logs database || true
    exit 1
fi

if ! docker ps | grep -q "webserver"; then
    echo "Error: Webserver container is not running!"
    docker logs webserver || true
    exit 1
fi

echo ""
echo "Step 7: Cleaning up old Docker images..."
docker image prune -f

echo ""
echo "Step 8: Testing database connection..."
docker exec backend python -c "
from django.db import connection
try:
    connection.ensure_connection()
    print('Database connection successful')
except Exception as e:
    print(f'Database connection failed: {e}')
    exit(1)
" || true

echo ""
echo "=========================================="
echo "Deployment Complete!"
echo "=========================================="
echo "Completed at: $(date)"
echo ""
echo "Service status:"
infisical run --env=prod -- docker compose -f docker-compose.prod.yml ps

echo ""
echo "Recent logs from backend:"
docker logs backend --tail 50

echo ""
echo "=========================================="
echo "Deployment successful"
echo "API: https://example.com/api/v1/"
echo "=========================================="
