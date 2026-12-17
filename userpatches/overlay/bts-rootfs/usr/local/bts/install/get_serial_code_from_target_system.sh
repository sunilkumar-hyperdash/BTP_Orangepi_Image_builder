#!/bin/bash

SERIAL_CODE=""
[ -f /mnt/install/var/lib/bts/device_information.json ] && SERIAL_CODE=$(jq --raw-output '.serial_code' /mnt/install/var/lib/bts/device_information.json)
[ "${SERIAL_CODE}"  = "null" ] && SERIAL_CODE=""
echo "${SERIAL_CODE}"
