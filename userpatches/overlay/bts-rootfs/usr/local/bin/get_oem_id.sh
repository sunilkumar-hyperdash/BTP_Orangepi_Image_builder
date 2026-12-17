#!/bin/sh

jq --raw-output '.oem_id' /var/lib/bts/device_information.json
