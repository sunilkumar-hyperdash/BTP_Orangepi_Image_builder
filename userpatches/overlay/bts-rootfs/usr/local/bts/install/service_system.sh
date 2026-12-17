#!/bin/bash

cd /usr/local/bts/install

while /bin/true;
do
	choice=$(dialog --menu "Choose operation:" 15 60 10 1 "Install software onto device (BioSystems)"  2 "Install software onto device (Horiba)" 3 "Run diagnostics" 4 "Give me a shell" 5 "Install development version onto device" 6 "Shutdown" 2>&1 > /dev/tty)
	case $choice in
		1)
			clear
			./do_install.sh production biosystems
			;;
		2)
			clear
			./do_install.sh production horiba
			;;
		3)
			clear
			./do_diagnostics.sh
			;;
		4)
			clear
			bash
			;;
		5)
			clear
			./do_install.sh development biosystems
			;;
		6)
			shutdown -h now
			;;
	esac
  [ $? -ne 0 ] && read -p "ERROR!" # pause to see the error
done
