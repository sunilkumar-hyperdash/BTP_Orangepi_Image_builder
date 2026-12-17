#!/bin/bash

USB_MOUNT="/mnt/usbdrive"

# Directory may not exist when no USB drive is connected.
[ -d "$USB_MOUNT" ] || {
    echo "false"
    exit 0
}

# Check whether an actual filesystem is mounted there.
if mountpoint -q "$USB_MOUNT"; then
    echo "true"
else
    echo "false"
fi
