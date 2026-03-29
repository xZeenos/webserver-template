#!/bin/bash

# restore-dev-db.sh
# Restores the latest production database backup from Restic to the development database

set -e

echo "=========================================="
echo "Development Database Restore from Restic"
echo "=========================================="

mkdir -p ./db_restore

echo ""
echo "Step 1: Restoring latest snapshot to ./db_restore..."
sudo rm -rf ./db_restore/var

docker run --rm \
    -e B2_ACCOUNT_ID="$B2_ACCOUNT_ID" \
    -e B2_ACCOUNT_KEY="$B2_ACCOUNT_KEY" \
    -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
    -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
    -v "$(pwd)/db_restore:/restore" \
    restic/restic:latest restore latest --target /restore

echo ""
echo "Step 2: Finding the SQL dump file..."
SQL_FILE=$(find ./db_restore -type f -name "*.sql" | sort -r | head -n 1)

if [ -z "$SQL_FILE" ]; then
    echo "Error: No SQL dump file found in restored backup!"
    exit 1
fi

echo "Found: $SQL_FILE"

echo ""
echo "Step 3: Checking if dev database container is running..."
DEV_DB="${POSTGRES_DB:-app_db}_dev"
if ! docker ps | grep -q "database-dev"; then
    echo "Dev database container is not running. Starting it..."
    docker compose -f docker-compose.dev.yml up -d postgres
    echo "Waiting for database to be ready..."
    sleep 10
fi

echo ""
echo "Step 4: Dropping and recreating development database..."
docker exec database-dev psql -U "$POSTGRES_USER" -c "DROP DATABASE IF EXISTS ${DEV_DB};"
docker exec database-dev psql -U "$POSTGRES_USER" -c "CREATE DATABASE ${DEV_DB};"

echo ""
echo "Step 5: Importing SQL dump into development database..."
docker cp "$SQL_FILE" database-dev:/tmp/restore.sql
docker exec database-dev psql -U "$POSTGRES_USER" -d "${DEV_DB}" -f /tmp/restore.sql
docker exec database-dev rm /tmp/restore.sql

echo ""
echo "=========================================="
echo "Restore Complete!"
echo "=========================================="
echo "Dev database '${DEV_DB}' populated from latest production backup."
echo ""
