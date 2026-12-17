#!/bin/sh

OEM_ID=$(/usr/local/bin/get_oem_id.sh)

# Force HDMI monitor to 1080p60
#xrandr --output HDMI-1 --primary --mode 1280x800 --rate 60

#xrandr -o inverted 
#xset -dpms
#xset s noblank
#xset s off
#openbox-session &

if [ -e /var/lib/bts/install ]; then
    echo "BTS: install mode active - kiosk not started"
    exit 0
fi

if [ ! -e /var/lib/bts/app ]; then
    echo "BTS: app marker absent - kiosk not started"
    exit 0
fi

PROFILE="/home/kiosk/.config/chromium"

echo "$(date) BTS kiosk startup"

# -------------------------------------------------
# Check for an already-running Chromium
# -------------------------------------------------

if pgrep -u kiosk -x chromium >/dev/null 2>&1; then
    echo "Chromium is already running. Not starting another instance."
    exit 0
fi

# -------------------------------------------------
# No Chromium running, so Singleton files are stale
# -------------------------------------------------

echo "Removing stale Chromium profile locks..."

rm -f \
    "$PROFILE/SingletonLock" \
    "$PROFILE/SingletonCookie" \
    "$PROFILE/SingletonSocket"

sleep 2

echo "BTS: app mode active - starting kiosk"

feh --bg-fill /boot/splash_bts_${OEM_ID}.png &
exec chromium --no-first-run --disable --disable-translate --disable-infobars --disable-suggestions-service --disable-save-password-bubble --start-maximized --kiosk --disable-session-crashed-bubble  --disable-dev-shm-usage  --incognito --disable-pinch  --force-device-scale-factor=1.10 http://localhost
