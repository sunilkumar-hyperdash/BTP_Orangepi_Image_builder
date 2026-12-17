#!/bin/bash
set -e

DATABASE_PATH=/mnt/install/var/lib/bts/database/bts.db
BACKUP_DATABASE_PATH=/mnt/install/var/lib/bts/database/bts.db.bak
BACKUP_DATABASE_ERROR_MIGRATING_PATH=/mnt/install/var/lib/bts/database/bts.db.bak.error.migrating
BACKEND_PATH=/usr/local/bts/backend

if [ -f "${DATABASE_PATH}" ]; then
  {
    echo "Applying migration on target system database..."
    pushd "${BACKEND_PATH}"
    mv -f "${DATABASE_PATH}" "${BACKUP_DATABASE_PATH}"
    pipenv run cli migrateDatabase "${BACKUP_DATABASE_PATH}" "${DATABASE_PATH}"
    popd
  } || {
    cp -f "${BACKUP_DATABASE_PATH}" "${BACKUP_DATABASE_ERROR_MIGRATING_PATH}"
    pushd "${BACKEND_PATH}"
    pipenv run cli createDatabase "/tmp/new.db"
    mv /tmp/new.db "${DATABASE_PATH}"
    popd
    echo ""
    echo "Target system database migration failed!"
    echo "  - A new database is created in order to maintain system working."
    echo "  - A backup is created on target system: /var/lib/bts/database/bts.db.bak.error.migrating"
    echo "  - The installation will continue."
    read -p ""
    exit 0
  }
else
  echo "Creating new database on target system..."
  pushd "${BACKEND_PATH}"
  pipenv run cli createDatabase "/tmp/new.db"
  mv /tmp/new.db "${DATABASE_PATH}"
  popd
fi
