#!/bin/bash

SERIAL_PORT="/dev/ttyACM0"
FIRMWARE="/usr/local/bts/firmware/BTS.bin"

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
# CHECK FIRMWARE
# ============================================================

progress 5 "Checking firmware file..."

if [ ! -f "$FIRMWARE" ]; then
    fail "Firmware file not found: $FIRMWARE"
fi


# ============================================================
# CHECK BOARD / DFU MODE
# ============================================================

progress 10 "Checking photometry board..."

if lsusb | grep -q "0483:df11"; then

    progress 25 "Raw board detected in DFU mode."

else

    # --------------------------------------------------------
    # Board isn't currently visible as DFU.
    #
    # If firmware already exists, request DFU using serial.
    # --------------------------------------------------------

    if [ -e "$SERIAL_PORT" ]; then

        progress 15 \
            "Existing firmware detected. Requesting DFU mode..."

        echo "(go_to_dfu_mode)" > "$SERIAL_PORT"

        progress 20 "Waiting for DFU mode..."

        DFU_FOUND=0

        for i in $(seq 1 20); do

            if lsusb | grep -q "0483:df11"; then
                DFU_FOUND=1
                break
            fi

            PERCENT=$((20 + (i * 15 / 20)))

            progress "$PERCENT" \
                "Waiting for DFU mode... (${i}/20)"

            sleep 1
        done

        if [ "$DFU_FOUND" -ne 1 ]; then
            fail "Photometry board did not enter DFU mode."
        fi

    else

        fail "No DFU device or photometry serial device detected."

    fi
fi


progress 35 "DFU device detected."

udevadm settle 2>/dev/null || true
sleep 1


# ============================================================
# PROGRAM RAW BOARD
# ============================================================

progress 40 "Starting raw-board firmware programming..."

cd /usr/local/bts/firmware || \
    fail "Unable to access firmware directory."


TMP_OUTPUT="/tmp/bts-dfu-raw-output.$$"

rm -f "$TMP_OUTPUT"


dfu-util \
    -d 0483:df11 \
    --alt 0 \
    -D "$FIRMWARE" \
    --dfuse-address 0x08000000 \
    -s 0x08000000:leave \
    >"$TMP_OUTPUT" 2>&1 &

DFU_PID=$!


FW_PERCENT=40

while kill -0 "$DFU_PID" 2>/dev/null
do

    if [ "$FW_PERCENT" -lt 85 ]; then
        FW_PERCENT=$((FW_PERCENT + 2))
    fi

    progress "$FW_PERCENT" \
        "Programming raw photometry board... Do not power off."

    sleep 1
done


wait "$DFU_PID"
RESULT=$?

cat "$TMP_OUTPUT"

rm -f "$TMP_OUTPUT"


if [ "$RESULT" -ne 0 ]; then
    fail "Raw-board firmware programming failed (dfu-util exit code $RESULT)."
fi


progress 90 "Firmware written. Finalizing..."

sleep 1

progress 100 "Raw-board firmware programmed successfully."

exit 0
