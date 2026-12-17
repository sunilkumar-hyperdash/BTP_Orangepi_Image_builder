#!/bin/bash
set -e

DEVICE_ID=$1

DATABASE_PATH=/mnt/install/var/lib/bts/database/bts.db
DATABASE_BACKUP_PATH="/tmp/bts.db.target_system.backup.${DEVICE_ID}"

if [ -f "${DATABASE_PATH}" ]; then
  echo "Creating backup database from target system..."
  cp "${DATABASE_PATH}" "${DATABASE_BACKUP_PATH}"

  USB_DRIVE_CONNECTED=$(/usr/local/bts/install/is_usbdrive_connected.sh)
  if [ "${USB_DRIVE_CONNECTED}" = "true" ]; then
    SERIAL_CODE=$(../get_serial_code_from_target_system.sh)
    echo "Copy database backup to a connected USB drive..."
    mkdir -p "/mnt/usbdrive/${SERIAL_CODE}"
    cp -f "${DATABASE_BACKUP_PATH}" "/mnt/usbdrive/${SERIAL_CODE}/bts.db"
  fi
fi
