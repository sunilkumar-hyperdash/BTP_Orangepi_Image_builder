import json
from enum import Enum
from threading import Lock
from typing import Optional

import eventlet
from injector import inject

from adapter.output.logging.logger import get_logger
from common.serial.serial import Serial
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.temperature.temperature import \
    Temperature
from . import serial_commands

logger = get_logger(__name__)

lock = Lock()


TEMPERATURE_MULTIPLIER = 10.0


class PumpDirections(Enum):
    SIP = 'sip'
    SPIT = 'spit'


class DeviceClient:
    @inject
    def __init__(self, serial: Serial):
        self.serial = serial

    def new_reading(self, integration_time: int):
        self.serial.send(serial_commands.NEW_READING_SEND_CMD.format(
            integration_time=integration_time)
        )

    def switch_led_on(self, led_number: int, led_intensity: int):
        self.serial.send(
            serial_commands.SWITCH_LED_ON_SEND_CMD.format(
                led_number=led_number, led_intensity=led_intensity
            )
        )

    def switch_leds_off(self):
        self.serial.send(serial_commands.SWITCH_LEDS_OFF_SEND_CMD)

    def light_reading(self, led_number: int, led_intensity: int,
                      integration_time: int,
                      reading_type: Optional[ReadingType] = None):
        reading_type_serialized = reading_type.serialize() \
            if reading_type is not None else ''
        self.serial.send(
            serial_commands.LIGHT_READING_SEND_CMD.format(
                led_number=led_number,
                led_intensity=led_intensity,
                integration_time=integration_time,
                reading_type_serialized=reading_type_serialized
            )
        )

    def ping(self, number: int):
        self.serial.send(serial_commands.PING_SEND_CMD.format(number=number))

    def set_sample_temperature(self, celsius: Temperature):
        new_temperature = int(celsius.value * TEMPERATURE_MULTIPLIER)
        self.serial.send(
            serial_commands.SET_SAMPLE_TEMPERATURE_SEND_CMD.format(
                new_temperature=new_temperature
            )
        )

    def switch_pump_on(self, steps: int, speed: int, direction: PumpDirections):
        self.serial.send(
            serial_commands.SWITCH_PUMP_ON_SEND_CMD.format(
                steps=steps, speed=speed, direction_value=direction.value)
        )

    def switch_pump_off(self):
        self.serial.send(serial_commands.SWITCH_PUMP_OFF_SEND_CMD)

    def get_current_date_time(self):
        self.serial.send(serial_commands.GET_CURRENT_DATE_TIME_SEND_CMD)

    def set_datetime(self, year: int, month: int, day: int, day_of_week: int,
                     hour: int, minutes: int, daylight_saving: int):
        # Monday 1
        year -= 2000
        daylight_saving_name = "+1" if daylight_saving == 1 \
            else str(daylight_saving)
        self.serial.send(
            serial_commands.SET_DATE_TIME_SEND_CMD.format(
                year=year, month=month, day=day, day_of_week=day_of_week,
                hour=hour, minutes=minutes,
                daylight_saving_name=daylight_saving_name
            )
        )

    def device_status(self):
        self.serial.send(serial_commands.DEVICE_STATUS_SEND_CMD)

    def listen_for_events(self, block: bool = False):
        event_raw = None
        decoded_event = None
        while event_raw is None:
            # Created a break here in order to make a suspension when
            # RealSerial looses it's connection.
            eventlet.sleep(0.05)
            event_raw = self.serial.recv()
            if event_raw is None or len(event_raw) == 0:
                if block:
                    event_raw = None
                    continue
                else:
                    return None
            try:
                decoded_event = json.loads(event_raw)
            except:
                logger.error(f'could not parse: {event_raw}. ')
                continue
            # if decoded_event['type'] == 'answer':
            #    lock.release()
        return decoded_event

    def go_to_dfu_mode(self):
        self.serial.send(serial_commands.GO_TO_DFU_MODE_SEND_CMD)

    def halt(self):
        self.serial.send(serial_commands.HALT_15_SEND_CMD)

    def set_sys_fan_pwm(self, period_percentage: int):
        self.serial.send(
            serial_commands.SET_SYS_FAN_PWM_SEND_CMD.format(
                period_percentage=period_percentage
            )
        )

    def set_cpu_fan_pwm(self, period_percentage: int):
        self.serial.send(
            serial_commands.SET_CPU_FAN_PWM_SEND_CMD.format(
                period_percentage=period_percentage
            )
        )

    def set_peltier_fan_pwm(self, period_percentage: int):
        self.serial.send(
            serial_commands.SET_PELTIER_FAN_PWM_SEND_CMD.format(period_percentage)
        )

    def enable_sample_temperature_control(self):
        self.serial.send(
            serial_commands.ENABLE_SAMPLE_TEMPERATURE_CONTROL_SEND_CMD
        )

    def disable_sample_temperature_control(self):
        self.serial.send(
            serial_commands.DISABLE_SAMPLE_TEMPERATURE_CONTROL_SEND_CMD
        )

    def beep(self):
        self.serial.send(serial_commands.BEEP_SEND_CMD)

    def get_fw_version(self):
        self.serial.send(serial_commands.GET_FW_VERSION_SEND_CMD)

    def get_peltier_fan_speed(self):
        self.serial.send(serial_commands.GET_PELTIER_FAN_SPEED_SEND_CMD)
