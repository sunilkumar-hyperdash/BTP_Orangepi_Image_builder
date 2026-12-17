#!/bin/sh

OEM_ID=$(/usr/local/bin/get_oem_id.sh)

/usr/bin/fim -T 1 -d /dev/fb0 -q -a /boot/splash_bts_${OEM_ID}_flipped.png < /dev/tty1 >/dev/tty1
