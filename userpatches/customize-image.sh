#!/bin/bash

# arguments: $RELEASE $LINUXFAMILY $BOARD $BUILD_DESKTOP
#
# This is the image customization script

# NOTE: It is copied to /tmp directory inside the image
# and executed there inside chroot environment
# so don't reference any files that are not already installed

# NOTE: If you want to transfer files between chroot and host
# userpatches/overlay directory on host is bind-mounted to /tmp/overlay in chroot
# The sd card's root path is accessible via $SDCARD variable.

RELEASE=$1
LINUXFAMILY=$2
BOARD=$3
BUILD_DESKTOP=$4

Main() {
	case $RELEASE in
		xenial)
			# your code here
			;;
		stretch)
			# your code here
			# InstallOpenMediaVault # uncomment to get an OMV 4 image
			;;
		buster)
			# your code here
			;;
		bullseye)
			# your code here
			;;
		bionic)
			# your code here
			;;
		focal)
			# your code here
			;;
		bookworm)
	                # your code here
			ConfigureBTSImage
	                ;;
	esac
} # Main

InstallOpenMediaVault() {
	# use this routine to create a Debian based fully functional OpenMediaVault
	# image (OMV 3 on Jessie, OMV 4 with Stretch). Use of mainline kernel highly
	# recommended!
	#
	# Please note that this variant changes Orange Pi default security 
	# policies since you end up with root password 'openmediavault' which
	# you have to change yourself later. SSH login as root has to be enabled
	# through OMV web UI first
	#
	# This routine is based on idea/code courtesy Benny Stark. For fixes,
	# discussion and feature requests please refer to
	# https://forum.armbian.com/index.php?/topic/2644-openmediavault-3x-customize-imagesh/

	echo root:openmediavault | chpasswd
	rm /root/.not_logged_in_yet
	. /etc/default/cpufrequtils
	export LANG=C LC_ALL="en_US.UTF-8"
	export DEBIAN_FRONTEND=noninteractive
	export APT_LISTCHANGES_FRONTEND=none

	case ${RELEASE} in
		jessie)
			OMV_Name="erasmus"
			OMV_EXTRAS_URL="https://github.com/OpenMediaVault-Plugin-Developers/packages/raw/master/openmediavault-omvextrasorg_latest_all3.deb"
			;;
		stretch)
			OMV_Name="arrakis"
			OMV_EXTRAS_URL="https://github.com/OpenMediaVault-Plugin-Developers/packages/raw/master/openmediavault-omvextrasorg_latest_all4.deb"
			;;
	esac

	# Add OMV source.list and Update System
	cat > /etc/apt/sources.list.d/openmediavault.list <<- EOF
	deb https://openmediavault.github.io/packages/ ${OMV_Name} main
	## Uncomment the following line to add software from the proposed repository.
	deb https://openmediavault.github.io/packages/ ${OMV_Name}-proposed main
	
	## This software is not part of OpenMediaVault, but is offered by third-party
	## developers as a service to OpenMediaVault users.
	# deb https://openmediavault.github.io/packages/ ${OMV_Name} partner
	EOF

	# Add OMV and OMV Plugin developer keys, add Cloudshell 2 repo for XU4
	if [ "${BOARD}" = "odroidxu4" ]; then
		add-apt-repository -y ppa:kyle1117/ppa
		sed -i 's/jessie/xenial/' /etc/apt/sources.list.d/kyle1117-ppa-jessie.list
	fi
	mount --bind /dev/null /proc/mdstat
	apt-get update
	apt-get --yes --force-yes --allow-unauthenticated install openmediavault-keyring
	apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys 7AA630A1EDEE7D73
	apt-get update

	# install debconf-utils, postfix and OMV
	HOSTNAME="${BOARD}"
	debconf-set-selections <<< "postfix postfix/mailname string ${HOSTNAME}"
	debconf-set-selections <<< "postfix postfix/main_mailer_type string 'No configuration'"
	apt-get --yes --force-yes --allow-unauthenticated  --fix-missing --no-install-recommends \
		-o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" install \
		debconf-utils postfix
	# move newaliases temporarely out of the way (see Ubuntu bug 1531299)
	cp -p /usr/bin/newaliases /usr/bin/newaliases.bak && ln -sf /bin/true /usr/bin/newaliases
	sed -i -e "s/^::1         localhost.*/::1         ${HOSTNAME} localhost ip6-localhost ip6-loopback/" \
		-e "s/^127.0.0.1   localhost.*/127.0.0.1   ${HOSTNAME} localhost/" /etc/hosts
	sed -i -e "s/^mydestination =.*/mydestination = ${HOSTNAME}, localhost.localdomain, localhost/" \
		-e "s/^myhostname =.*/myhostname = ${HOSTNAME}/" /etc/postfix/main.cf
	apt-get --yes --force-yes --allow-unauthenticated  --fix-missing --no-install-recommends \
		-o Dpkg::Options::="--force-confdef" -o Dpkg::Options::="--force-confold" install \
		openmediavault

	# install OMV extras, enable folder2ram and tweak some settings
	FILE=$(mktemp)
	wget "$OMV_EXTRAS_URL" -qO $FILE && dpkg -i $FILE
	
	/usr/sbin/omv-update
	# Install flashmemory plugin and netatalk by default, use nice logo for the latter,
	# tweak some OMV settings
	. /usr/share/openmediavault/scripts/helper-functions
	apt-get -y -q install openmediavault-netatalk openmediavault-flashmemory
	AFP_Options="mimic model = Macmini"
	SMB_Options="min receivefile size = 16384\nwrite cache size = 524288\ngetwd cache = yes\nsocket options = TCP_NODELAY IPTOS_LOWDELAY"
	xmlstarlet ed -L -u "/config/services/afp/extraoptions" -v "$(echo -e "${AFP_Options}")" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/services/smb/extraoptions" -v "$(echo -e "${SMB_Options}")" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/services/flashmemory/enable" -v "1" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/services/ssh/enable" -v "1" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/services/ssh/permitrootlogin" -v "0" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/system/time/ntp/enable" -v "1" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/system/time/timezone" -v "UTC" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/system/network/dns/hostname" -v "${HOSTNAME}" /etc/openmediavault/config.xml
	xmlstarlet ed -L -u "/config/system/monitoring/perfstats/enable" -v "0" /etc/openmediavault/config.xml
	echo -e "OMV_CPUFREQUTILS_GOVERNOR=${GOVERNOR}" >>/etc/default/openmediavault
	echo -e "OMV_CPUFREQUTILS_MINSPEED=${MIN_SPEED}" >>/etc/default/openmediavault
	echo -e "OMV_CPUFREQUTILS_MAXSPEED=${MAX_SPEED}" >>/etc/default/openmediavault
	for i in netatalk samba flashmemory ssh ntp timezone interfaces cpufrequtils monit collectd rrdcached ; do
		/usr/sbin/omv-mkconf $i
	done
	/sbin/folder2ram -enablesystemd || true
	sed -i 's|-j /var/lib/rrdcached/journal/ ||' /etc/init.d/rrdcached

	# Fix multiple sources entry on ARM with OMV4
	sed -i '/stretch-backports/d' /etc/apt/sources.list

	# rootfs resize to 7.3G max and adding omv-initsystem to firstrun -- q&d but shouldn't matter
	echo 15500000s >/root/.rootfs_resize
	sed -i '/systemctl\ disable\ orangepi-firstrun/i \
	mv /usr/bin/newaliases.bak /usr/bin/newaliases \
	export DEBIAN_FRONTEND=noninteractive \
	sleep 3 \
	apt-get install -f -qq python-pip python-setuptools || exit 0 \
	pip install -U tzupdate \
	tzupdate \
	read TZ </etc/timezone \
	/usr/sbin/omv-initsystem \
	xmlstarlet ed -L -u "/config/system/time/timezone" -v "${TZ}" /etc/openmediavault/config.xml \
	/usr/sbin/omv-mkconf timezone \
	lsusb | egrep -q "0b95:1790|0b95:178a|0df6:0072" || sed -i "/ax88179_178a/d" /etc/modules' /usr/lib/orangepi/orangepi-firstrun
	sed -i '/systemctl\ disable\ orangepi-firstrun/a \
	sleep 30 && sync && reboot' /usr/lib/orangepi/orangepi-firstrun

	# add USB3 Gigabit Ethernet support
	echo -e "r8152\nax88179_178a" >>/etc/modules

	case ${BOARD} in
		odroidxu4)
			HMP_Fix='; taskset -c -p 4-7 $i '
			# Cloudshell stuff (fan, lcd, missing serials on 1st CS2 batch)
			echo "H4sIAKdXHVkCA7WQXWuDMBiFr+eveOe6FcbSrEIH3WihWx0rtVbUFQqCqAkYGhJn
			tF1x/vep+7oebDfh5DmHwJOzUxwzgeNIpRp9zWRegDPznya4VDlWTXXbpS58XJtD
			i7ICmFBFxDmgI6AXSLgsiUop54gnBC40rkoVA9rDG0SHHaBHPQx16GN3Zs/XqxBD
			leVMFNAz6n6zSWlEAIlhEw8p4xTyFtwBkdoJTVIJ+sz3Xa9iZEMFkXk9mQT6cGSQ
			QL+Cr8rJJSmTouuuRzfDtluarm1aLVHksgWmvanm5sbfOmY3JEztWu5tV9bCXn4S
			HB8RIzjoUbGvFvPw/tmr0UMr6bWSBupVrulY2xp9T1bruWnVga7DdAqYFgkuCd3j
			vORUDQgej9HPJxmDDv+3WxblBSuYFH8oiNpHz8XvPIkU9B3JVCJ/awIAAA==" \
			| tr -d '[:blank:]' | base64 --decode | gunzip -c >/usr/local/sbin/cloudshell2-support.sh
			chmod 755 /usr/local/sbin/cloudshell2-support.sh
			apt install -y i2c-tools odroid-cloudshell cloudshell2-fan
			sed -i '/systemctl\ disable\ orangepi-firstrun/i \
			lsusb | grep -q -i "05e3:0735" && sed -i "/exit\ 0/i echo 20 > /sys/class/block/sda/queue/max_sectors_kb" /etc/rc.local \
			/usr/sbin/i2cdetect -y 1 | grep -q "60: 60" && /usr/local/sbin/cloudshell2-support.sh' /usr/lib/orangepi/orangepi-firstrun
			;;
		bananapim3|nanopifire3|nanopct3plus|nanopim3)
			HMP_Fix='; taskset -c -p 4-7 $i '
			;;
		edge*|ficus|firefly-rk3399|nanopct4|nanopim4|nanopineo4|renegade-elite|roc-rk3399-pc|rockpro64)
			HMP_Fix='; taskset -c -p 4-5 $i '
			;;
	esac
	echo "* * * * * root for i in \`pgrep \"ftpd|nfsiod|smbd|afpd|cnid\"\` ; do ionice -c1 -p \$i ${HMP_Fix}; done >/dev/null 2>&1" \
		>/etc/cron.d/make_nas_processes_faster
	chmod 600 /etc/cron.d/make_nas_processes_faster

	# add SATA port multiplier hint if appropriate
	[ "${LINUXFAMILY}" = "sunxi" ] && \
		echo -e "#\n# If you want to use a SATA PM add \"ahci_sunxi.enable_pmp=1\" to bootargs above" \
		>>/boot/boot.cmd

	# Filter out some log messages
	echo ':msg, contains, "do ionice -c1" ~' >/etc/rsyslog.d/omv-orangepi.conf
	echo ':msg, contains, "action " ~' >>/etc/rsyslog.d/omv-orangepi.conf
	echo ':msg, contains, "netsnmp_assert" ~' >>/etc/rsyslog.d/omv-orangepi.conf
	echo ':msg, contains, "Failed to initiate sched scan" ~' >>/etc/rsyslog.d/omv-orangepi.conf

	# Fix little python bug upstream Debian 9 obviously ignores
	if [ -f /usr/lib/python3.5/weakref.py ]; then
		wget -O /usr/lib/python3.5/weakref.py \
		https://raw.githubusercontent.com/python/cpython/9cd7e17640a49635d1c1f8c2989578a8fc2c1de6/Lib/weakref.py
	fi

	# clean up and force password change on first boot
	umount /proc/mdstat
	chage -d 0 root
} # InstallOpenMediaVault

UnattendedStorageBenchmark() {
	# Function to create Orange Pi images ready for unattended storage performance testing.
	# Useful to use the same OS image with a bunch of different SD cards or eMMC modules
	# to test for performance differences without wasting too much time.

	rm /root/.not_logged_in_yet

	apt-get -qq install time

	wget -qO /usr/local/bin/sd-card-bench.sh https://raw.githubusercontent.com/ThomasKaiser/sbc-bench/master/sd-card-bench.sh
	chmod 755 /usr/local/bin/sd-card-bench.sh

	sed -i '/^exit\ 0$/i \
	/usr/local/bin/sd-card-bench.sh &' /etc/rc.local
} # UnattendedStorageBenchmark

InstallAdvancedDesktop()
{
	apt-get install -yy transmission libreoffice libreoffice-style-tango meld remmina thunderbird kazam avahi-daemon
	[[ -f /usr/share/doc/avahi-daemon/examples/sftp-ssh.service ]] && cp /usr/share/doc/avahi-daemon/examples/sftp-ssh.service /etc/avahi/services/
	[[ -f /usr/share/doc/avahi-daemon/examples/ssh.service ]] && cp /usr/share/doc/avahi-daemon/examples/ssh.service /etc/avahi/services/
	apt clean
} # InstallAdvancedDesktop


ConfigureBTSImage()
{
    echo "================================================="
    echo " Configuring BTS production image"
    echo " Release : $RELEASE"
    echo " Board   : $BOARD"
    echo " Family  : $LINUXFAMILY"
    echo " Desktop : $BUILD_DESKTOP"
    echo "================================================="

    export DEBIAN_FRONTEND=noninteractive

    # --------------------------------------------------
    # 1. Install BTS system dependencies
    # --------------------------------------------------

    echo "[BTS] Installing packages..."

    apt-get update

    apt-get install -y \
        supervisor \
        nginx \
        curl \
        vim \
        rsync \
        sqlite3 \
        python3 \
        python3-pip \
        python3-venv \
        pipenv \
        chromium \
        lightdm \
        openbox \
        feh \
	fim \
	dfu-util \
	mtd-utils \
	jq \
        x11-xserver-utils \
	plymouth \
        plymouth-themes \
	uuid-runtime \
	python3-tk
    
    apt-get purge -y chrony
: <<'COMMENT'
    # --------------------------------------------------
    # 2. Install BTS root filesystem overlay
    # --------------------------------------------------

    echo "[BTS] Installing root filesystem overlay..."

    if [ ! -d /tmp/overlay/bts-rootfs ]; then
        echo "ERROR: /tmp/overlay/bts-rootfs not found"
        return 1
    fi

    cp -a --no-preserve=ownership,mode /tmp/overlay/bts-rootfs/. /
    # Restore canonical ownership/modes for critical system directories.

    chown root:root / /etc /usr /var /home
    chmod 755 / /etc /usr /var /home
   
    echo "[BTS] Root filesystem overlay installed."

    # --------------------------------------------------
    # 2A. Configure BTS Plymouth boot splash
    # --------------------------------------------------

    echo "[BTS] Configuring Plymouth boot splash..."

    PLYMOUTH_THEME="bts"
    PLYMOUTH_DIR="/usr/share/plymouth/themes/${PLYMOUTH_THEME}"

    if [ ! -f "${PLYMOUTH_DIR}/bts.plymouth" ]; then
       echo "ERROR: ${PLYMOUTH_DIR}/bts.plymouth missing"
       return 1
    fi

    if [ ! -f "${PLYMOUTH_DIR}/bts.script" ]; then
      echo "ERROR: ${PLYMOUTH_DIR}/bts.script missing"
      return 1
    fi

    if [ ! -f "${PLYMOUTH_DIR}/splash.png" ]; then
      echo "ERROR: ${PLYMOUTH_DIR}/splash.png missing"
      return 1
    fi

    chmod 644 \
       "${PLYMOUTH_DIR}/bts.plymouth" \
       "${PLYMOUTH_DIR}/bts.script" \
       "${PLYMOUTH_DIR}/splash.png"

    # Make sure Plymouth wasn't masked during previous testing
    systemctl unmask plymouth-start.service 2>/dev/null || true
    systemctl unmask plymouth-quit.service 2>/dev/null || true
    systemctl unmask plymouth-quit-wait.service 2>/dev/null || true

    # Select BTS theme
    plymouth-set-default-theme "${PLYMOUTH_THEME}"

    ACTIVE_THEME="$(plymouth-set-default-theme)"

    echo "[BTS] Active Plymouth theme: ${ACTIVE_THEME}"

    if [ "${ACTIVE_THEME}" != "${PLYMOUTH_THEME}" ]; then
       echo "ERROR: Failed to select BTS Plymouth theme"
       return 1
    fi
 
    mkdir -p \
    /var/log/bts/backend \
    /var/log/supervisor

    touch /var/log/supervisor.log

    chmod 755 /var/log/bts
    chmod 755 /var/log/bts/backend
    chmod 755 /var/log/supervisor
    chmod 644 /var/log/supervisor.log

    # Remove Orange Pi default desktop autologin configuration.
    # BTS uses kiosk/Openbox through 50-kiosk.conf.
    rm -f /etc/lightdm/lightdm.conf.d/22-orangepi-autologin.conf

    # --------------------------------------------------
    # 3. Create required directories
    # --------------------------------------------------

    echo "[BTS] Creating runtime directories..."

    mkdir -p \
        /var/lib/bts \
        /var/lib/bts/database \
        /var/lib/bts/software_upgrade \
        /var/lib/bts/software_upgrade/versions \
        /var/lib/bts/software_upgrade/zips \
        /var/log/bts/backend \
        /var/log/supervisor \
        /usr/local/bts

    # --------------------------------------------------
    # 4. Create kiosk user
    # --------------------------------------------------

    echo "[BTS] Configuring kiosk user..."

    if ! id kiosk >/dev/null 2>&1; then
        useradd \
            --create-home \
            --shell /bin/bash \
            --groups audio,video,input,render,plugdev \
            kiosk
    fi

    chown -R kiosk:kiosk /home/kiosk

    # --------------------------------------------------
    # 4A. Configure Openbox autostart for BTS kiosk
    # --------------------------------------------------

    echo "[BTS] Configuring Openbox kiosk autostart..."

    mkdir -p /home/kiosk/.config/openbox

    cat > /home/kiosk/.config/openbox/autostart <<'EOF'
# Openbox Autostart for BTS Kiosk
/usr/local/bin/kiosk.sh > /home/kiosk/kiosk_boot.log 2>&1 &
EOF

    chown -R kiosk:kiosk /home/kiosk/.config
    chmod 755 /home/kiosk/.config/openbox
    chmod 755 /home/kiosk/.config/openbox/autostart

    echo "[BTS] Openbox kiosk autostart configured."

    # ============================================================
    # FINAL BTS ROOTFS SANITY CHECK
    # ============================================================

     echo "[BTS] Verifying final root filesystem ownership..."

     VERIFY_FAILED=0

     for dir in / /etc /usr /var /home; do
        uid=$(stat -c '%u' "$dir")
        gid=$(stat -c '%g' "$dir")
        mode=$(stat -c '%a' "$dir")

        echo "[BTS] $dir -> uid=$uid gid=$gid mode=$mode"

        if [ "$uid" -ne 0 ] || [ "$gid" -ne 0 ]; then
           echo "ERROR: $dir must be owned by root:root"
           VERIFY_FAILED=1
        fi
    done

    # /root has intentionally different permissions
    root_uid=$(stat -c '%u' /root)
    root_gid=$(stat -c '%g' /root)
    root_mode=$(stat -c '%a' /root)

    echo "[BTS] /root -> uid=$root_uid gid=$root_gid mode=$root_mode"

    if [ "$root_uid" -ne 0 ] || \
       [ "$root_gid" -ne 0 ] || \
       [ "$root_mode" != "700" ]; then
       echo "ERROR: /root must be root:root mode 700"
       VERIFY_FAILED=1
    fi

    if [ "$VERIFY_FAILED" -ne 0 ]; then
       echo "============================================"
       echo "ERROR: BTS root filesystem verification FAILED"
       echo "Image build must not continue."
       echo "============================================"
       exit 1
    fi

    echo "============================================"
    echo "[BTS] Root filesystem verification PASSED"
    echo "============================================"
    
    # --------------------------------------------------
    # 5. Verify BTS runtime symlinks from overlay
    # --------------------------------------------------

    echo "[BTS] Checking runtime links..."

    for LINK in backend frontend firmware; do
        if [ ! -L "/usr/local/bts/$LINK" ]; then
            echo "WARNING: /usr/local/bts/$LINK is not a symlink"
        fi
    done

    echo "[BTS] Configuring nginx..."

    # Remove Debian/Orange Pi default nginx site
    rm -f /etc/nginx/sites-enabled/default

    # Enable BTS site
    ln -sf /etc/nginx/sites-available/bts \
           /etc/nginx/sites-enabled/bts

    nginx -t || {
       echo "ERROR: BTS nginx configuration invalid"
       return 1
    }

    # --------------------------------------------------
    # 6. Enable BTS services
    # --------------------------------------------------

    echo "[BTS] Enabling services..."

    systemctl enable supervisor.service || true
    systemctl enable nginx.service || true
    systemctl enable lightdm.service || true

    [ -f /etc/systemd/system/install.service ] &&
        systemctl enable install.service || true

    [ -f /etc/systemd/system/bts-framebuffer.service ] &&
        systemctl enable bts-framebuffer.service || true
    
    echo "[BTS] Disabling local HDMI/VT console..."
    echo "[BTS] Configuring UART7 serial console..."

    # HDMI/VT must not have a login console
    systemctl disable getty@tty1.service 2>/dev/null || true
    systemctl mask getty@tty1.service 2>/dev/null || true

    # UART7 maintenance/debug login console
    mkdir -p /etc/systemd/system/getty.target.wants

    rm -f /etc/systemd/system/getty.target.wants/serial-getty@ttyS7.service

    ln -s /lib/systemd/system/serial-getty@.service \
         /etc/systemd/system/getty.target.wants/serial-getty@ttyS7.service
    # --------------------------------------------------
    # 7. Validate nginx configuration
    # --------------------------------------------------

    echo "[BTS] Checking nginx..."

    nginx -t || {
        echo "ERROR: nginx configuration failed"
        return 1
    }

    # --------------------------------------------------
    # 8. Validate supervisor configuration
    # --------------------------------------------------

    echo "[BTS] Checking supervisor..."

    /usr/bin/supervisord \
        -n \
        -c /etc/supervisor/supervisord.conf \
        --help >/dev/null 2>&1 || true

    # --------------------------------------------------
    # 9. Fix BTS executable permissions
    # --------------------------------------------------

    echo "[BTS] Fixing BTS executable permissions..."

    # Runtime scripts installed by the rootfs overlay.  The overlay copy uses
    # --no-preserve=mode, so executable bits must be restored explicitly.
    for script in \
        /usr/local/bin/kiosk.sh \
        /usr/local/bin/wait-for-bts-x.sh \
        /usr/local/bin/bts-display-setup.sh \
        /usr/local/bin/get_oem_id.sh \
        /usr/local/bin/splash.sh \
        /usr/local/bts/install/nand-sata-install-bts \
        /usr/local/bts/install/numeric_keypad.py
    do
        if [ -f "$script" ]; then
            chmod 755 "$script"
            chown root:root "$script"
        fi
    done

    # Installation scripts must remain executable.
    if [ -d /usr/local/bts/install ]; then
        find /usr/local/bts/install -type d -exec chmod 755 {} +
        find /usr/local/bts/install -type f -name '*.sh' -exec chmod 755 {} +
        echo "[BTS] Install script permissions fixed."
    else
        echo "[BTS] WARNING: /usr/local/bts/install does not exist."
    fi

    # Fail the build if critical launchers/helpers are present but not executable.
    for script in \
        /usr/local/bin/kiosk.sh \
        /usr/local/bin/wait-for-bts-x.sh \
        /usr/local/bts/install/nand-sata-install-bts \
        /usr/local/bts/install/numeric_keypad.py
    do
        if [ -f "$script" ] && [ ! -x "$script" ]; then
            echo "ERROR: $script is not executable"
            return 1
        fi
    done

    echo "[BTS] Creating first-boot installation marker..."

    touch /var/lib/bts/install
    chmod 644 /var/lib/bts/install

    # --------------------------------------------------
    # OPi3B: Linux gpu driver enable
    # --------------------------------------------------

    echo "[BTS] Configuring RK3566 GPU..."

    mkdir -p /etc/modules-load.d

    cat > /etc/modules-load.d/bts-gpu.conf <<'EOF'
       panfrost
EOF

    echo "[BTS] GPU module configured: panfrost"
    # --------------------------------------------------
    # OPi3B: Linux serial console on UART7 M2
    # --------------------------------------------------

    #if [ "$BOARD" = "orangepi3b" ]; then
    #   echo "[BTS] Configuring Linux console for UART7..."

    #   if [ -f /boot/boot.cmd ]; then
    #      sed -i \
    #          's/console=ttyS2,1500000/console=ttyS7,1500000/g' \
    #          /boot/boot.cmd

    #      mkimage -C none -A arm -T script \
    #         -d /boot/boot.cmd /boot/boot.scr
    #  fi
    #fi
    
    # --------------------------------------------------
    # 10. Build final initramfs
    # --------------------------------------------------

    echo "[BTS] Updating initramfs..."

    update-initramfs -u

    if [ $? -ne 0 ]; then
        echo "ERROR: update-initramfs failed"
        return 1
    fi

    echo "[BTS] Initramfs updated successfully."

    # --------------------------------------------------
    # 11. Clean apt cache
    # --------------------------------------------------

    apt-get clean

    echo "================================================="
    echo " BTS production image customization complete"
    echo "================================================="
COMMENT
}

Main "$@"
