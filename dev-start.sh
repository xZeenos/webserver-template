#!/bin/bash

# dev-start.sh
# Quick start script for development environment

set -e

echo "=========================================="
echo "Django API - Development Environment"
echo "=========================================="
echo ""

# Ask if user wants to restore prod data
echo "Do you want to restore production data to dev database? (y/n)"
read -r response

if [[ "$response" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Restoring production backup..."
    infisical run --env=dev -- ./db_restore/restore-dev-db.sh
fi

echo ""
echo "Starting development environment..."
infisical run --env=dev -- docker compose -f docker-compose.dev.yml up -d

echo ""
echo "Waiting for services to be ready..."
sleep 15

echo ""
echo "=========================================="
echo "Development environment is ready!"
echo "=========================================="
echo ""
echo "Access points:"
echo "  API:           http://localhost:8080/api/v1/"
echo "  Swagger UI:    http://localhost:8080/api/docs/"
echo "  Django Admin:  http://localhost:8080/admin/"
echo "  PostgreSQL:    localhost:5432"
echo "  Redis:         localhost:6379"
echo ""
echo "Useful commands:"
echo "  View API logs:       docker logs backend-dev -f"
echo "  Run tests:           docker exec backend-dev pytest --cov=apps"
echo "  Run linter:          docker exec backend-dev ruff check apps/ config/ core/"
echo "  Django shell:        docker exec -it backend-dev python manage.py shell"
echo "  Make migrations:     docker exec backend-dev python manage.py makemigrations"
echo "  Stop environment:    docker compose -f docker-compose.dev.yml down"
echo ""
echo "Container status:"
docker compose -f docker-compose.dev.yml ps
echo ""
echo "=========================================="
