#!/bin/bash

export DISPLAY=:0
logger -t BTS-INSTALL "install.sh started"

xset -dpms
xset s off
xset s noblank


logger -t BTS-INSTALL "starting xterm"
SHOW_DISTRIBUTORS_SERVICE_MENU_FILE_PATH="/var/lib/bts/show_distributors_install_menu"

XTERM_OPTIONS=(
    -fa "DejaVu Sans Mono"
    -fs 12
    -bg "#0087d7"
    -fg white
    -bd "#0087d7"
    -bw 0
    +sb
    -title "BTS_INSTALLER"
)

if [ -f "$SHOW_DISTRIBUTORS_SERVICE_MENU_FILE_PATH" ]; then
    exec xterm "${XTERM_OPTIONS[@]}" \
	 -e bash -c '
            logger -t BTS-INSTALL "xterm shell running"
            clear
	    sleep 0.5
	    logger -t BTS-INSTALL "starting dialog/menu"
	    exec /usr/local/bts/install/service_system_distributors.sh
	  '
else
    exec xterm "${XTERM_OPTIONS[@]}" \
	    -e bash -c '
               clear
	       sleep 0.5
	       exec /usr/local/bts/install/service_system_complete.sh
	    '
fi
