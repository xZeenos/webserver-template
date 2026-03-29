#!/bin/sh
# Watch for new backup files and upload them to B2 via restic

BACKUP_DIR="/var/lib/postgresql/backups"

echo "Restic backup watcher started. Monitoring: $BACKUP_DIR"

while inotifywait -e create "$BACKUP_DIR"; do
    echo "New backup detected — running restic backup..."
    restic backup "$BACKUP_DIR"

    echo "Pruning old snapshots (keep 7 daily, 4 weekly)..."
    restic forget --keep-daily 7 --keep-weekly 4 --prune

    echo "Backup and prune complete."
done
