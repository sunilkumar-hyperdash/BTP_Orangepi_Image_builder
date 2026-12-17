#!/bin/bash
set -e

DEVICE_ID=$1

DATABASE_PATH=/mnt/install/var/lib/bts/database/bts.db
DATABASE_BACKUP_PATH="/tmp/bts.db.target_system.backup.${DEVICE_ID}"

if [ -f "${DATABASE_BACKUP_PATH}" ]; then
  echo "Move database backup to target system..."
  cp "${DATABASE_BACKUP_PATH}" "${DATABASE_PATH}"
  rm "${DATABASE_BACKUP_PATH}"
fi
