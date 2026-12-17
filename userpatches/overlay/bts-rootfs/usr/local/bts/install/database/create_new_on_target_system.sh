#!/bin/bash
set -e

DATABASE_PATH=/mnt/install/var/lib/bts/database/bts.db
BACKEND_PATH=/usr/local/bts/backend

echo "Creating new database on target system..."
pushd "${BACKEND_PATH}"
pipenv run cli createDatabase "/tmp/new.db"
rm -f "${DATABASE_PATH}"
mv /tmp/new.db "${DATABASE_PATH}"
popd
