#!/usr/bin/env bash
set -euo pipefail
DB_PATH="data/sales.db"
BACKUP_DIR=${1:-backups}
LOG_DIR="logs"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
SNAP="${BACKUP_DIR}/sales_snapshot_${TIMESTAMP}.db"
ARCHIVE=$BACKUP_DIR/sales_backup_$TIMESTAMP.tar.gz

mkdir -p $BACKUP_DIR
sqlite3 $DB_PATH ".backup '$SNAP'"
tar -czf ${ARCHIVE} -C "$BACKUP_DIR" "$(basename "$SNAP")"
rm -f "$SNAP"
if command -v sha256sum >/dev/null 2>&1; then
    shasum -a 256 ${ARCHIVE}> ${ARCHIVE}.sha256
else
    sha256sum ${ARCHIVE}> ${ARCHIVE}.sha256
fi

find $LOG_DIR -name "*.log" -mtime +7d -delete

echo "Backup completed: ${ARCHIVE}"
