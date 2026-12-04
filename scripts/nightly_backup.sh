#!/usr/bin/env bash

DB_PATH="data/sales.db"
BACKUP_DIR=${1:-backups}
LOG_DIR="logs"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
ARCHIVE_PATH=$BACKUP_DIR/sales_backup_$TIMESTAMP.tar.gz

mkdir -p $BACKUP_DIR
tar -czf $ARCHIVE_PATH $DB_PATH

sha256sum $ARCHIVE_PATH > $ARCHIVE_PATH.sha256
find $LOG_DIR -name "*.log" -mtime +7d -delete

echo "Backup completed: $ARCHIVE_PATH"
