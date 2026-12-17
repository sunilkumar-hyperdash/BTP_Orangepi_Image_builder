#!/bin/bash
set -e

MOUNT_ROOT="/mnt/install"
MOUNT_BOOT="/mnt/install/boot"

echo "Detecting running root filesystem..."

# Get root= argument from kernel command line
root_uuid=$(sed -e 's/^.*root=//' -e 's/ .*$//' < /proc/cmdline)

# Find actual running root partition
root_partition=$(blkid | tr -d '":' | grep "${root_uuid}" | awk '{print $1}' | head -1)

if [ -z "$root_partition" ]; then
    # More reliable fallback
    root_partition=$(findmnt -n -o SOURCE /)
fi

root_partition=$(readlink -f "$root_partition")

if [ ! -b "$root_partition" ]; then
    echo "ERROR: Could not determine running root partition."
    exit 1
fi

echo "Running root partition : $root_partition"

# Get parent device.
# Example:
# /dev/mmcblk1p2 -> mmcblk1
root_parent=$(lsblk -no PKNAME "$root_partition" | head -1)

if [ -z "$root_parent" ]; then
    echo "ERROR: Could not determine running root device."
    exit 1
fi

root_partition_device="/dev/$root_parent"

echo "Running root device    : $root_partition_device"

# ---------------------------------------------------------
# Find the OTHER MMC device.
#
# Running system:
#   /dev/mmcblk1
#
# Target eMMC:
#   /dev/mmcblk0
# ---------------------------------------------------------

emmccheck=""

for dev in /dev/mmcblk[0-9]; do

    [ -b "$dev" ] || continue

    if [ "$dev" != "$root_partition_device" ]; then

        # Prefer actual eMMC device.
        # eMMC normally has boot0 and boot1.
        if [ -b "${dev}boot0" ] && [ -b "${dev}boot1" ]; then
            emmccheck="$dev"
            break
        fi

    fi
done

# Fallback: use the other MMC block device
if [ -z "$emmccheck" ]; then

    for dev in /dev/mmcblk[0-9]; do

        [ -b "$dev" ] || continue

        if [ "$dev" != "$root_partition_device" ]; then
            emmccheck="$dev"
            break
        fi

    done

fi

if [ -z "$emmccheck" ]; then
    echo "ERROR: Could not find target eMMC."
    exit 1
fi

echo "Target eMMC            : $emmccheck"

# ---------------------------------------------------------
# NEW BTS PARTITION LAYOUT
#
# p1 = FAT32 BOOT
# p2 = EXT4 ROOT
# ---------------------------------------------------------

dest_boot="${emmccheck}p1"
dest_root="${emmccheck}p2"

echo "Target boot partition  : $dest_boot"
echo "Target root partition  : $dest_root"

# ---------------------------------------------------------
# If target is not partitioned yet, this can happen before
# nand-sata-install-bts runs.
# ---------------------------------------------------------

if [ ! -b "$dest_root" ]; then
    echo "Target root partition does not exist yet."
    echo "Nothing to mount."
    exit 0
fi

if [ ! -b "$dest_boot" ]; then
    echo "Target boot partition does not exist yet."
    echo "Nothing to mount."
    exit 0
fi

# ---------------------------------------------------------
# Remove any old mounts
# ---------------------------------------------------------

if mountpoint -q "$MOUNT_BOOT"; then
    umount "$MOUNT_BOOT"
fi

if mountpoint -q "$MOUNT_ROOT"; then
    umount "$MOUNT_ROOT"
fi

mkdir -p "$MOUNT_ROOT"

# ---------------------------------------------------------
# Mount ROOT first
# ---------------------------------------------------------

echo "Mounting target root..."

mount "$dest_root" "$MOUNT_ROOT"

# ---------------------------------------------------------
# Mount BOOT inside target root
# ---------------------------------------------------------

mkdir -p "$MOUNT_BOOT"

echo "Mounting target boot..."

mount "$dest_boot" "$MOUNT_BOOT"

# ---------------------------------------------------------
# Verify
# ---------------------------------------------------------

actual_root=$(findmnt -n -o SOURCE "$MOUNT_ROOT" || true)
actual_boot=$(findmnt -n -o SOURCE "$MOUNT_BOOT" || true)

actual_root=$(readlink -f "$actual_root")
actual_boot=$(readlink -f "$actual_boot")

expected_root=$(readlink -f "$dest_root")
expected_boot=$(readlink -f "$dest_boot")

echo
echo "Mounted root : $actual_root -> $MOUNT_ROOT"
echo "Mounted boot : $actual_boot -> $MOUNT_BOOT"

if [ "$actual_root" != "$expected_root" ]; then
    echo "ERROR: Incorrect root filesystem mounted."
    exit 1
fi

if [ "$actual_boot" != "$expected_boot" ]; then
    echo "ERROR: Incorrect boot filesystem mounted."
    exit 1
fi

# Root filesystem sanity check
if [ ! -d "$MOUNT_ROOT/etc" ]; then
    echo "ERROR: Target does not appear to contain a Linux root filesystem."
    exit 1
fi

echo
echo "Target system mounted successfully."
