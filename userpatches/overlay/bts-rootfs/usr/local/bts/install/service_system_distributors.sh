#!/bin/bash

SHOW_DISTRIBUTORS_SERVICE_MENU_FILE_PATH="/var/lib/bts/show_distributors_install_menu"
OEM_TAG=$(cat ${SHOW_DISTRIBUTORS_SERVICE_MENU_FILE_PATH})

cd /usr/local/bts/install

while /bin/true;
do
	choice=$(dialog --menu "Choose operation:" 15 70 10 \
	1 "Install software onto device (${OEM_TAG})"  \
	2 "Burn firmware on a raw photometry board (without firmware)" \
	3 "Shutdown" 2>&1 > /dev/tty)
	case $choice in
		1)
			clear
			./do_install.sh production ${OEM_TAG}
			;;
		2)
      clear
      ./burn_on_a_raw_board.sh
			;;
		3)
      echo "(halt 15)" > /dev/ttyACM0
      echo "(halt 15)" > /dev/ttyACM1 # in case of firmware burned, new dev is used
			shutdown -h now
			;;
	esac
  [ $? -ne 0 ] && read -p "ERROR!" # pause to see the error
done
