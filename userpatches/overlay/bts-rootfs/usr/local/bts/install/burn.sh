#!/bin/bash

SERIAL_PORT="/dev/ttyACM0"
FIRMWARE="/usr/local/bts/firmware/BTS.bin"

# ============================================================
# PROGRESS
# ============================================================

progress()
{
    local percent="$1"
    shift
    local message="$*"

    echo "BTS_FW_PROGRESS:${percent}:${message}"
}


fail()
{
    progress 0 "Firmware programming failed."
    echo "ERROR: $*" >&2
    exit 1
}


# ============================================================
# CHECK FIRMWARE FILE
# ============================================================

progress 5 "Checking firmware file..."

if [ ! -f "$FIRMWARE" ]; then
    fail "Firmware file not found: $FIRMWARE"
fi


# ============================================================
# CHECK / ENTER DFU MODE
# ============================================================

progress 10 "Checking photometry board..."

if lsusb | grep -q "0483:df11"; then

    progress 20 "Board already in DFU mode."

else

    progress 15 "Preparing photometry board for firmware programming..."

    if [ ! -e "$SERIAL_PORT" ]; then
        fail "Photometry board not found on $SERIAL_PORT"
    fi

    # Request DFU mode.
    # MCU resets immediately, therefore don't wait for an ACK.
    echo "(go_to_dfu_mode)" > "$SERIAL_PORT"

    progress 20 "Waiting for photometry board to enter DFU mode..."

    DFU_FOUND=0

    for i in $(seq 1 20); do

        if lsusb | grep -q "0483:df11"; then
            DFU_FOUND=1
            break
        fi

        # Move from 20 -> 35 while waiting for DFU
        PERCENT=$((20 + (i * 15 / 20)))

        progress "$PERCENT" \
            "Waiting for DFU mode... (${i}/20)"

        sleep 1
    done

    if [ "$DFU_FOUND" -ne 1 ]; then
        fail "Device did not enter DFU mode."
    fi

fi


# ============================================================
# DFU DEVICE READY
# ============================================================

progress 35 "DFU device detected."

udevadm settle 2>/dev/null || true
sleep 1


# ============================================================
# PREPARE FIRMWARE PROGRAMMING
# ============================================================

progress 40 "Starting firmware programming..."

cd /usr/local/bts/firmware || \
    fail "Unable to access firmware directory."

TMP_OUTPUT="/tmp/bts-dfu-output.$$"

rm -f "$TMP_OUTPUT"


# ============================================================
# START DFU-UTIL
# ============================================================

dfu-util \
    -d 0483:df11 \
    --alt 0 \
    -D "$FIRMWARE" \
    --dfuse-address 0x08000000 \
    -s 0x08000000:leave \
    >"$TMP_OUTPUT" 2>&1 &

DFU_PID=$!


# ============================================================
# SHOW ACTIVITY WHILE PROGRAMMING
#
# dfu-util versions don't all expose easily parseable live
# percentages when redirected.
#
# Therefore show continuing activity from 40 -> 85.
#
# It never reaches 100 here. 90/100 are only reported after
# successful programming.
# ============================================================

FW_PERCENT=40

while kill -0 "$DFU_PID" 2>/dev/null
do

    if [ "$FW_PERCENT" -lt 85 ]; then
        FW_PERCENT=$((FW_PERCENT + 2))
    fi

    progress "$FW_PERCENT" \
        "Programming photometry firmware... Do not power off."

    sleep 1

done


# ============================================================
# GET DFU-UTIL RESULT
# ============================================================

wait "$DFU_PID"
RESULT=$?


# ============================================================
# DISPLAY / SAVE DFU OUTPUT
# ============================================================

cat "$TMP_OUTPUT"


# ============================================================
# HANDLE DFU RESULT
#
# IMPORTANT:
#
# STM32 can successfully finish:
#
#   Erase done.
#   Download done.
#   File downloaded successfully
#
# Then ":leave" resets the MCU immediately.
#
# The USB DFU interface disappears before dfu-util receives
# the final status and dfu-util can report:
#
#   Submitting leave request...
#   dfu-util: Error during download get_status
#
# with exit code 74.
#
# This is NOT considered a firmware programming failure,
# provided the download was explicitly reported successful.
# ============================================================

if [ "$RESULT" -ne 0 ]; then

    if grep -q "File downloaded successfully" "$TMP_OUTPUT" &&
       grep -q "Submitting leave request" "$TMP_OUTPUT" &&
       grep -q "Error during download get_status" "$TMP_OUTPUT"; then

        echo "WARNING: DFU device disconnected during leave/reset." >&2
        echo "Firmware download completed successfully." >&2

        RESULT=0

    else

        echo "ERROR: dfu-util failed with exit code $RESULT" >&2

        rm -f "$TMP_OUTPUT"

        fail "Firmware programming failed (dfu-util exit code $RESULT)."

    fi

fi


# ============================================================
# CLEANUP
# ============================================================

rm -f "$TMP_OUTPUT"


# ============================================================
# COMPLETE
# ============================================================

progress 90 "Firmware written successfully. Device restarting..."

sleep 2

progress 100 "Firmware programmed successfully."

exit 0
