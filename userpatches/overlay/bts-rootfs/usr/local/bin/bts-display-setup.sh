#!/bin/bash

OEM_ID=$(/usr/local/bin/get_oem_id.sh)

IMAGE="/boot/splash_bts_${OEM_ID}.png"

LOG=/var/log/bts-display-setup.log

exec >>"$LOG" 2>&1

echo "===== BTS DISPLAY SETUP $(date) ====="

export DISPLAY=:0
export XAUTHORITY=/var/run/lightdm/root/:0

echo "DISPLAY=$DISPLAY"
echo "XAUTHORITY=$XAUTHORITY"

/usr/bin/xrandr --query

/usr/bin/xrandr --output HDMI-1 --mode 1024x600 --rotate inverted
echo "xrandr rotate rc=$?"

/usr/bin/xset -dpms
echo "xset dpms rc=$?"

/usr/bin/xset s off
echo "xset screensaver rc=$?"

/usr/bin/xset s noblank
echo "xset noblank rc=$?"

if [ -f "$IMAGE" ]; then
    /usr/bin/feh --bg-fill "$IMAGE"
fi

exit 0
