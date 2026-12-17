#!/bin/bash

set -Ee
set -o pipefail

# ============================================================
# BTS INSTALLATION
#
# Usage:
#   ./do_install.sh production biosystems
#
# Normal stdout/stderr -> /var/log/bts/install.log
# Interactive dialogs  -> /dev/tty
# ============================================================

DEVICE_TAG="${1:-}"
OEM_ID="${2:-}"

INSTALL_DIR="/usr/local/bts/install"
LOG_DIR="/var/log/bts"
LOG_FILE="${LOG_DIR}/install.log"

TARGET_EXISTING=0
DEVICE_ID=""
PREVIOUS_SERIAL_CODE=""

PROGRESS_FIFO=""
PROGRESS_PID=""
PROGRESS_FD_OPEN=0
INSTALL_STAGE="Starting installation"
NAND_PROGRESS_FIFO=""
NAND_PID=""


# ============================================================
# INITIAL SETUP
# ============================================================

cd "$INSTALL_DIR"

mkdir -p "$LOG_DIR"
touch "$LOG_FILE"
chmod 644 "$LOG_FILE"

# Everything printed normally from this point goes to the log.
exec >>"$LOG_FILE" 2>&1


# ============================================================
# LOGGING
# ============================================================

log()
{
    printf '[%s] %s\n' \
        "$(date '+%Y-%m-%d %H:%M:%S')" \
        "$*"
}


# ============================================================
# PROGRESS BAR
# ============================================================

start_progress()
{
    local initial="${1:-0}"
    local message="${2:-Starting installation...}"

    # Make sure an old gauge is not still running.
    stop_progress

    PROGRESS_FIFO="/tmp/bts-install-progress.$$"

    rm -f "$PROGRESS_FIFO"
    mkfifo "$PROGRESS_FIFO"

    dialog \
        --title "BTS System Installation" \
        --backtitle "BTS Biosystems" \
        --gauge "$message" \
        10 70 "$initial" \
        <"$PROGRESS_FIFO" \
        >/dev/tty 2>/dev/tty &

    PROGRESS_PID=$!

    # Open FIFO after dialog has started reading it.
    exec 5>"$PROGRESS_FIFO"
    PROGRESS_FD_OPEN=1

    rm -f "$PROGRESS_FIFO"
    PROGRESS_FIFO=""
}


progress()
{
    local percent="$1"
    local message="$2"

    if [ "$PROGRESS_FD_OPEN" -eq 1 ]; then
        printf '%s\nXXX\n%s\nXXX\n' \
            "$percent" "$message" >&5
    fi

    log "PROGRESS ${percent}%: ${message}"
}


stop_progress()
{
    if [ "$PROGRESS_FD_OPEN" -eq 1 ]; then
        exec 5>&-
        PROGRESS_FD_OPEN=0
    fi

    if [ -n "$PROGRESS_PID" ]; then
        wait "$PROGRESS_PID" 2>/dev/null || true
        PROGRESS_PID=""
    fi

    if [ -n "$PROGRESS_FIFO" ]; then
        rm -f "$PROGRESS_FIFO" 2>/dev/null || true
        PROGRESS_FIFO=""
    fi
}


# ============================================================
# ERROR HANDLING
# ============================================================

installation_error()
{
    local rc=$?

    # Prevent recursive ERR handling while cleaning up.
    trap - ERR
    set +e

    stop_progress

    # Clean up the eMMC progress channel/backend if an error occurred there.
    if [ -n "${NAND_PID:-}" ]; then
        kill "$NAND_PID" 2>/dev/null || true
        wait "$NAND_PID" 2>/dev/null || true
        NAND_PID=""
    fi
    if [ -n "${NAND_PROGRESS_FIFO:-}" ]; then
        rm -f "$NAND_PROGRESS_FIFO" 2>/dev/null || true
        NAND_PROGRESS_FIFO=""
    fi

    log ""
    log "============================================================"
    log "BTS INSTALLATION FAILED"
    log "Stage      : $INSTALL_STAGE"
    log "Return code: $rc"
    log "============================================================"

    dialog \
        --title "BTS Installation Failed" \
        --msgbox \
        "Installation failed.

Stage:
${INSTALL_STAGE}

Error code: ${rc}

Diagnostic log:
${LOG_FILE}" \
        15 68 \
        >/dev/tty 2>/dev/tty

    exit "$rc"
}

trap installation_error ERR

# ============================================================
# RUN FIRMWARE BURN WITH INSTALLER PROGRESS
# ============================================================

run_firmware_burn()
{
    local burn_script="/usr/local/bts/install/burn.sh"
    local fifo="/tmp/bts-firmware-progress.$$"

    local burn_pid
    local burn_rc
    local line
    local fw_percent
    local main_percent
    local message

    rm -f "$fifo"

    if ! mkfifo "$fifo"; then
        log "ERROR: Unable to create firmware progress FIFO."
        return 1
    fi

    progress 1 "Firmware burn selected. Preparing photometry board..."

    log "Starting firmware burn with progress monitoring."

    # Start firmware burner
    stdbuf -oL -eL "$burn_script" >"$fifo" 2>&1 &
    burn_pid=$!

    # Read burn.sh output live
    while IFS= read -r line
    do
        case "$line" in

            BTS_FW_PROGRESS:*)

                fw_percent="${line#BTS_FW_PROGRESS:}"
                fw_percent="${fw_percent%%:*}"

                message="${line#BTS_FW_PROGRESS:${fw_percent}:}"

                if [[ "$fw_percent" =~ ^[0-9]+$ ]]; then

                    # Map firmware 0-100% into
                    # installer progress 1-4%.

                    if [ "$fw_percent" -lt 25 ]; then
                        main_percent=1

                    elif [ "$fw_percent" -lt 50 ]; then
                        main_percent=2

                    elif [ "$fw_percent" -lt 90 ]; then
                        main_percent=3

                    else
                        main_percent=4
                    fi

                    progress "$main_percent" "$message"
                fi
                ;;

            *)
                # Normal dfu-util output goes to installer log
                log "$line"
                ;;
        esac

    done < "$fifo"

    # Get burn.sh return code
    set +e
    wait "$burn_pid"
    burn_rc=$?
    set -e

    rm -f "$fifo"

    if [ "$burn_rc" -ne 0 ]; then
        log "Firmware burn failed with return code: $burn_rc"
        return "$burn_rc"
    fi

    progress 4 "Photometry firmware programmed successfully."

    log "Photometry firmware programming completed successfully."

    return 0
}



# ============================================================
# START LOG
# ============================================================

log ""
log "============================================================"
log "BTS INSTALLATION STARTED"
log "============================================================"
log "Device tag : ${DEVICE_TAG}"
log "OEM ID     : ${OEM_ID}"
log "Hostname   : $(hostname)"
log "Kernel     : $(uname -r)"
log "Date       : $(date)"
log "Root       : $(findmnt -n -o SOURCE / 2>/dev/null || true)"
log "Boot       : $(findmnt -n -o SOURCE /boot 2>/dev/null || true)"
log ""

log "===== BLOCK DEVICES ====="
lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS || true
log "========================="
log ""


# ============================================================
# CHECK EXISTING TARGET
# ============================================================

INSTALL_STAGE="Checking existing target system"

log "$INSTALL_STAGE"

# This is intentionally allowed to return 2:
# 0 = existing target
# 2 = blank eMMC
set +e
./mount_target_system.sh
mount_rc=$?
set -e

case "$mount_rc" in

    0)
        TARGET_EXISTING=1

        log "Existing target system mounted."

        DEVICE_ID=$(./get_device_id_from_target_system.sh || true)

        if [ -n "$DEVICE_ID" ]; then
            log "Existing device ID: $DEVICE_ID"
        else
            DEVICE_ID=$(uuidgen)
            log "No existing device ID."
            log "Generated device ID: $DEVICE_ID"
        fi

        PREVIOUS_SERIAL_CODE=$(
            ./get_serial_code_from_target_system.sh || true
        )

        if [ -n "$PREVIOUS_SERIAL_CODE" ]; then
            log "Existing serial code: $PREVIOUS_SERIAL_CODE"
        else
            log "No existing serial code found."
        fi
        ;;

    2)
        TARGET_EXISTING=0

        log "Blank eMMC detected."

        DEVICE_ID=$(uuidgen)

        log "Generated device ID: $DEVICE_ID"
        ;;

    *)
        log "ERROR: mount_target_system.sh returned $mount_rc"
        return_code="$mount_rc"
        false
        ;;
esac


# ============================================================
# STOP BACKEND
# ============================================================

INSTALL_STAGE="Stopping backend services"

log "$INSTALL_STAGE"

# Failure here should not abort installation.
supervisorctl stop all || true


# ============================================================
# OPTIONAL PHOTOMETRY FIRMWARE
# ============================================================

INSTALL_STAGE="Photometry firmware selection"

log "Displaying firmware burn question."

if dialog \
        --title "Burning Firmware" \
        --yesno \
        "Do you want to burn firmware on a photometry board?" \
        7 52 \
        >/dev/tty 2>/dev/tty
then

    clear >/dev/tty 2>/dev/tty || true
    dialog --clear >/dev/tty 2>/dev/tty || true

    INSTALL_STAGE="Burning photometry firmware"

    log "$INSTALL_STAGE"

    start_progress 1 "Preparing photometry firmware..."

    if ! run_firmware_burn; then
        stop_progress
        installation_error "Firmware programming failed."
    fi

    log "Firmware burn completed successfully."

else

    clear >/dev/tty 2>/dev/tty || true
    dialog --clear >/dev/tty 2>/dev/tty || true

    log "Firmware burn skipped by operator."

    start_progress 5 "Preparing installation..."

fi
# ============================================================
# INSTALLATION
# ============================================================

progress 5 "Checking target system..."


# ============================================================
# START INSTALLATION PROGRESS
# ============================================================

start_progress 5 "Preparing installation..."

progress 5 "Checking target system..."


# ============================================================
# BACKUP EXISTING DATABASE
# ============================================================

if [ "$TARGET_EXISTING" -eq 1 ]; then

    INSTALL_STAGE="Backing up existing database"

    progress 10 "Backing up existing database..."

    pushd database >/dev/null

    ./create_backup_from_target_system.sh "$DEVICE_ID"

    popd >/dev/null


    INSTALL_STAGE="Unmounting existing target"

    progress 15 "Preparing target storage..."

    ./umount_target_system.sh

else

    progress 15 "Preparing blank target storage..."

fi


# ============================================================
# MAIN eMMC INSTALLATION
# ============================================================

INSTALL_STAGE="Installing BTS system onto eMMC"

progress 20 "Preparing eMMC installation..."
log "Starting nand-sata-install-bts"

NAND_PROGRESS_FIFO="/tmp/bts-nand-progress.$$"
NAND_PID=""

rm -f "$NAND_PROGRESS_FIFO"
mkfifo "$NAND_PROGRESS_FIFO"

# Run the backend installer separately. It emits:
# BTS_PROGRESS:<percent>:<message>
set +e
./nand-sata-install-bts >"$NAND_PROGRESS_FIFO" 2>>"$LOG_FILE" &
NAND_PID=$!

while IFS= read -r line; do
    case "$line" in
        BTS_PROGRESS:*)
            data="${line#BTS_PROGRESS:}"
            percent="${data%%:*}"
            message="${data#*:}"

            if [[ "$percent" =~ ^[0-9]+$ ]] &&
               (( percent >= 20 && percent <= 70 )); then
                progress "$percent" "$message"
            else
                log "Ignoring invalid NAND progress message: $line"
            fi
            ;;
        *)
            [ -n "$line" ] && log "[nand-install] $line"
            ;;
    esac
done <"$NAND_PROGRESS_FIFO"

wait "$NAND_PID"
NAND_RC=$?

rm -f "$NAND_PROGRESS_FIFO"
NAND_PROGRESS_FIFO=""
NAND_PID=""

set -e

if [ "$NAND_RC" -ne 0 ]; then
    log "nand-sata-install-bts failed with status $NAND_RC"
    INSTALL_STAGE="Installing BTS system onto eMMC"
    (exit "$NAND_RC")
fi

log "nand-sata-install-bts completed successfully."
progress 70 "BTS system installed successfully."


# ============================================================
# REMOUNT NEW TARGET
# ============================================================

INSTALL_STAGE="Mounting installed target system"

progress 75 "Mounting installed system..."

./mount_target_system.sh


# ============================================================
# CREATE DATABASE
# ============================================================

INSTALL_STAGE="Creating BTS database"

progress 80 "Creating BTS database..."

pushd database >/dev/null

./create_new_on_target_system.sh

popd >/dev/null


# ============================================================
# CONFIGURE APPLICATION STARTUP
# ============================================================

INSTALL_STAGE="Configuring BTS application"

progress 85 "Configuring BTS application..."

./make_app_start_in_target_system.sh


# ============================================================
# DEVICE INFORMATION
#
# Stop gauge because create_device_information.sh may need
# interactive input/dialogs.
# ============================================================

INSTALL_STAGE="Creating device information"

progress 90 "Preparing device information..."

sleep 1

stop_progress

log "Starting device information configuration."

./create_device_information.sh \
    "$DEVICE_ID" \
    "$DEVICE_TAG" \
    "$OEM_ID" \
    "$PREVIOUS_SERIAL_CODE"

log "Device information completed."


# ============================================================
# FINALIZATION PROGRESS
# ============================================================

start_progress 92 "Finalizing installation..."


# ============================================================
# REMOVE INSTALLATION SYSTEM
# ============================================================

INSTALL_STAGE="Removing installation files"

progress 94 "Cleaning installation files..."

./remove_installation_in_target_system.sh


# ============================================================
# UNMOUNT TARGET
# ============================================================

INSTALL_STAGE="Unmounting target system"

progress 98 "Finalizing target system..."

./umount_target_system.sh


# ============================================================
# SUCCESS
# ============================================================

INSTALL_STAGE="Installation completed"

progress 100 "Installation completed successfully."

sleep 1

stop_progress


log ""
log "============================================================"
log "BTS INSTALLATION COMPLETED SUCCESSFULLY"
log "Device ID : $DEVICE_ID"
log "Device tag: $DEVICE_TAG"
log "OEM ID    : $OEM_ID"
log "============================================================"
log ""


dialog \
    --title "BTS Installation" \
    --msgbox \
    "Installation completed successfully.

Device ID:
${DEVICE_ID}" \
    10 60 \
    >/dev/tty 2>/dev/tty

clear >/dev/tty

exit 0
