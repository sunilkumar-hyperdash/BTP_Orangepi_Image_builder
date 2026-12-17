#!/bin/bash

DEVICE_ID=""
[ -f /mnt/install/var/lib/bts/device_information.json ] && DEVICE_ID=$(jq --raw-output '.device_id' /mnt/install/var/lib/bts/device_information.json)
[ "${DEVICE_ID}"  = "null" ] && DEVICE_ID=""
echo "${DEVICE_ID}"
