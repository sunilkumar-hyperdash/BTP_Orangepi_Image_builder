#!/bin/bash
set -e

mkdir -p /mnt/install/var/lib/bts
touch /mnt/install/var/lib/bts/app
rm -f /mnt/install/var/lib/bts/install
sync
