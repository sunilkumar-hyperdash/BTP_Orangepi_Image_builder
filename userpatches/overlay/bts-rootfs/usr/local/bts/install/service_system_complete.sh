#!/bin/bash

cd /usr/local/bts/install

while /bin/true;
do
	choice=$(dialog --menu "Choose operation:" 17 70 12 \
	0 "Rotate screen" \
	1 "Install software onto device 83001-SF (BioSystems BDPL)"  \
	2 "Install software onto device 83000 (BioSystems)"  \
	3 "Install software onto device 83000-SF (Horiba)" \
	4 "Install software onto device 83002-SF (Elga Tama)" \
	5 "Run diagnostics" \
	6 "Give me a shell" \
	7 "Burn firmware on a photometry board" \
	8 "Shutdown" 2>&1 > /dev/tty)
	case $choice in
		0)
			xrandr -o normal
			# ToDo: If the touchpad is needed we should first install the package and run the next command
			# xinput set-prop "ILITEK ILITEK-TP" "Coordinate Transformation Matrix" 1 0 0 0 1 0 0 0 1
			;;
		1)
			clear
			./do_install.sh production biosystems
			;;
		2)
			clear
			./do_install.sh production_biosystems_bcn biosystems_bcn
			;;
		3)
			clear
			./do_install.sh production_horiba horiba
			;;
		4)
			clear
			./do_install.sh production_elga_tama elga_tama
			;;
		5)
			clear
			./do_diagnostics.sh
			;;
		6)
			clear
			bash
			;;
		7)
			clear
			./burn_on_a_raw_board.sh
			;;
		8)
      		echo "(halt 15)" > /dev/ttyACM0
      		echo "(halt 15)" > /dev/ttyACM1 # in case of firmware burned, new dev is used
			shutdown -h now
			;;
	esac
  [ $? -ne 0 ] && read -p "ERROR!" # pause to see the error
done
