#!/bin/bash
set -e

MOUNT_ROOT="/mnt/install"
MOUNT_BOOT="/mnt/install/boot"

# Don't let our own working directory hold the filesystem busy
cd /

echo "Syncing filesystems..."
sync

# 1. Unmount BOOT first
if mountpoint -q "$MOUNT_BOOT"; then
    echo "Unmounting target boot: $MOUNT_BOOT"

    if ! umount "$MOUNT_BOOT"; then
        echo "ERROR: Cannot unmount $MOUNT_BOOT"
        echo "Processes using it:"
        fuser -vm "$MOUNT_BOOT" 2>/dev/null || true
        exit 1
    fi

    echo "Boot partition unmounted."
fi

# 2. Unmount ROOT second
if mountpoint -q "$MOUNT_ROOT"; then
    echo "Unmounting target root: $MOUNT_ROOT"

    if ! umount "$MOUNT_ROOT"; then
        echo "ERROR: Cannot unmount $MOUNT_ROOT"
        echo "Processes using it:"
        fuser -vm "$MOUNT_ROOT" 2>/dev/null || true
        exit 1
    fi

    echo "Root partition unmounted."
fi

sync

echo "Target system completely unmounted."
