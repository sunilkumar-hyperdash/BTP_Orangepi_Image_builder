
#!/bin/bash
set -e

DEVICE_ID=$1
DEVICE_TAG=$2
OEM_ID=$3
SERIAL_CODE=$4

validinput=0
previous_serial_code=""
serial_code_device_product_number=""

BIOSYSTEMS_BCN_SERIAL_CODE_DEVICE_PRODUCT_NUMBER="83000"
BIOSYSTEMS_BDPL_SERIAL_CODE_DEVICE_PRODUCT_NUMBER="00000"
ELGA_TAMA_SERIAL_CODE_DEVICE_PRODUCT_NUMBER="83002"
BIOSYSTEMS_SERIAL_CODE_NUMBER_MAX_LENGTH=5

BIOSYSTEMS_BDPL_OEM_ID="biosystems"
BIOSYSTEMS_BCN_OEM_ID="biosystems_bcn"
HORIBA_OEM_ID="horiba"
ELGA_TAMA_OEM_ID="elga_tama"

function getSerialCodeLastDigits() {
  local serial_code="$1"
  # Get the length of the serial code
  length=${#serial_code}
  # Get the last digits of the serial code
  if [ "$length" -gt $BIOSYSTEMS_SERIAL_CODE_NUMBER_MAX_LENGTH ]; then
      serial_code_right_digits=${serial_code: -$BIOSYSTEMS_SERIAL_CODE_NUMBER_MAX_LENGTH}
  else
      serial_code_right_digits=$serial_code
  fi
  echo $serial_code_right_digits
}

function getSerialCode() {
    local previous_serial_code="$1"
    local serial_code=""
    local result=0

    # Remove CR/LF
    previous_serial_code=$(printf '%s' "$previous_serial_code" | tr -d '\r\n')

    # ==========================================================
    # EXISTING SERIAL FOUND
    # Show it to operator and allow CONFIRM or EDIT
    # ==========================================================
    if [ -n "$previous_serial_code" ] &&
       [ "$previous_serial_code" != "null" ]; then

        echo "Existing serial number found: [$previous_serial_code]" >&2

        set +e

        dialog \
            --clear \
            --title "Verify Serial Number" \
            --yes-label "CONFIRM" \
            --no-label "EDIT" \
            --defaultno \
            --yesno \
            "Existing Serial Number:

        ${previous_serial_code}

Please verify the serial number.

Select CONFIRM to keep this serial number.
Select EDIT to enter a different serial number." \
            14 58 \
            >/dev/tty 2>/dev/tty

        result=$?

        set -e

        # ------------------------------------------------------
        # CONFIRM
        # ------------------------------------------------------
        if [ "$result" -eq 0 ]; then

            echo "Operator confirmed serial number: [$previous_serial_code]" >&2

            printf '%s\n' "$previous_serial_code"
            return 0
        fi

        # ------------------------------------------------------
        # EDIT
        # ------------------------------------------------------
        echo "Operator selected EDIT for serial number." >&2
    else
        echo "No existing serial number. Requesting new serial." >&2
    fi


    # ==========================================================
    # NEW SERIAL / EDIT EXISTING SERIAL
    #
    # IMPORTANT:
    # numeric_keypad.py is NOT modified and receives NO argument.
    # ==========================================================
    while true
    do
        serial_code=""

        set +e

        serial_code=$(
            sudo env \
                DISPLAY=:0 \
                XAUTHORITY=/home/kiosk/.Xauthority \
                /usr/bin/python3 \
                /usr/local/bts/install/numeric_keypad.py
        )

        result=$?

        set -e

        # Keypad requested retry/re-entry
        if [ "$result" -eq 2 ]; then
            continue
        fi

        if [ "$result" -ne 0 ]; then
            echo "ERROR: Numeric keypad failed with code $result" >&2
            return 1
        fi

        # Remove CR/LF
        serial_code=$(printf '%s' "$serial_code" | tr -d '\r\n')

        # Validate 1-5 numeric digits
        if [[ "$serial_code" =~ ^[0-9]{1,5}$ ]]; then

            serial_code=$(getSerialCodeLastDigits "$serial_code")

            echo "Operator entered serial number: [$serial_code]" >&2

            printf '%s\n' "$serial_code"
            return 0
        fi

        echo "ERROR: Invalid serial number returned by keypad: [$serial_code]" >&2
    done
}

function formatBiosystemsSerialCode() {
  local serial_code="$1"
  # Get the last digits of the serial code
  serial_code=$(getSerialCodeLastDigits "${serial_code}")
  # Remove leading zeros if any
  serial_code=$(echo "$serial_code" | sed 's/^0*//')
  # Pad with zeros on the left if necessary
  serial_code=$(printf "%0${BIOSYSTEMS_SERIAL_CODE_NUMBER_MAX_LENGTH}d" "$serial_code")
  echo "${serial_code}"
}

if [ "$OEM_ID" == "${HORIBA_OEM_ID}" ]; then
  previous_serial_code="${SERIAL_CODE}"
fi

if [ "$OEM_ID" == "${BIOSYSTEMS_BDPL_OEM_ID}" ] || [ "$OEM_ID" == "${BIOSYSTEMS_BCN_OEM_ID}" ] || [ "$OEM_ID" == "${ELGA_TAMA_OEM_ID}" ]; then
  previous_serial_code=$(getSerialCodeLastDigits "${SERIAL_CODE}")
  if [ "$OEM_ID" == "${BIOSYSTEMS_BCN_OEM_ID}" ]; then
    serial_code_device_product_number="${BIOSYSTEMS_BCN_SERIAL_CODE_DEVICE_PRODUCT_NUMBER}"
  elif [ "$OEM_ID" == "${BIOSYSTEMS_BDPL_OEM_ID}" ]; then
    serial_code_device_product_number="${BIOSYSTEMS_BDPL_SERIAL_CODE_DEVICE_PRODUCT_NUMBER}"
  elif [ "$OEM_ID" == "${ELGA_TAMA_OEM_ID}" ]; then
    serial_code_device_product_number="${ELGA_TAMA_SERIAL_CODE_DEVICE_PRODUCT_NUMBER}"
  else
    serial_code_device_product_number=""
  fi
fi

SERIAL=$(getSerialCode "${previous_serial_code}")
if [ "$OEM_ID" == "${BIOSYSTEMS_BDPL_OEM_ID}" ] || [ "$OEM_ID" == "${BIOSYSTEMS_BCN_OEM_ID}" ] || [ "$OEM_ID" == "${ELGA_TAMA_OEM_ID}" ]; then
  SERIAL=$(formatBiosystemsSerialCode "${SERIAL}")
fi
SERIAL="${serial_code_device_product_number}${SERIAL}"

printf "{\n  \"device_id\": \"${DEVICE_ID}\", \n  \"serial_code\": \"${SERIAL}\", \n  \"device_tag\": \"${DEVICE_TAG}\", \n  \"oem_id\": \"${OEM_ID}\"\n}\n" > /mnt/install/var/lib/bts/device_information.json
printf "BTS${SERIAL}" > /mnt/install/etc/hostname
sync
