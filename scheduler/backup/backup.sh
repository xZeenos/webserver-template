#!/bin/bash
export PGPASSWORD="${POSTGRES_PASSWORD}"
pg_dump -h database -U ${POSTGRES_USER} -f /var/lib/postgresql/backups/db_backup_$(date +\%F_%H-%M-%S).sql ${POSTGRES_DB}
