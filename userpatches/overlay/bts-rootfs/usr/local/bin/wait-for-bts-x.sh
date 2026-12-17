#!/bin/bash

export DISPLAY=:0
export XAUTHORITY=/var/run/lightdm/root/:0

logger -t BTS-INSTALL "Waiting for X/Openbox"

for i in $(seq 1 150); do
    if xprop -root >/dev/null 2>&1; then
        if xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null |
           grep -q "window id"; then

            logger -t BTS-INSTALL "X/Openbox ready"
            exit 0
        fi
    fi

    sleep 0.1
done

logger -t BTS-INSTALL "ERROR: X/Openbox not ready"
exit 1
