import datetime
import json
import random

import eventlet

from adapter.internal.device.client.serial.FakeSerial import FakeSerial
from adapter.internal.device.client import serial_commands, serial_responses
from adapter.local_software_versions_container.fake_local_software_versions_container import \
    CURRENT_VERSION_FIRMWARE_COMMIT_ID
from adapter.output.logging.logger import get_logger
from apps.api.config.photometer_config import PhotometerConfig
from domain.device.read.technique.sum_placing.reading_type import ReadingType

logger = get_logger(__name__)

FAKE_PHOTOMETER_VERSION = 'photometer-fake.version'


def fake_photometer(config: PhotometerConfig):
    logger.info('Starting')
    device = FakeSerial(
        endpoint='DEVICE', should_block=not config.is_running_tests
    )
    current_temperature = 340
    number_of_samples = 10
    baselines = {}
    while True:
        message = device.recv()
        tokens = message.replace('(', '').replace(')', '').split(' ')
        command = tokens[0]
        if command == serial_commands.LIGHT_READING:
            led_number = int(tokens[1])
            led_intensity = int(tokens[2])
            integration_time = int(tokens[3])
            reading_type = ReadingType(tokens[4]) if tokens[4] else ''
            device.send(json.dumps(
                {'type': serial_responses.ANSWER,
                 'status': serial_responses.OK_VALUE,
                 'command': serial_commands.LIGHT_READING,
                 'led_number': led_number,
                 'led_intensity': led_intensity,
                 'integration_time': integration_time
                 }))
            if not reading_type:
                result_ph2 = random.randint(400001, 700000)
                result_ph1 = int(
                    round(((result_ph2 - random.randint(100000, 400000)) / 2))
                )
            elif reading_type in [ReadingType.BASELINE_CALIBRATION,
                                  ReadingType.BASELINE,
                                  ReadingType.ABSORBANCE_BASELINE]:
                result_ph1 = 1048000
                result_ph2 = 1048000
                baselines[led_number] = (result_ph1, result_ph2)
            else:
                _, ref_baseline = baselines[led_number]
                result_ph2 = ref_baseline
                result_ph1 = int(
                    round(((result_ph2 - random.randint(100000, 400000)) / 2))
                )

            device.send(json.dumps(
                {'type': serial_responses.NEW_READING,
                 'status': serial_responses.OK_VALUE,
                 'photodiode_1': result_ph1,
                 'photodiode_2': result_ph2
                 }))
        elif command == serial_commands.SWITCH_LED_ON:
            led_number = int(tokens[1])
            led_intensity = int(tokens[2])
            device.send(json.dumps(
                {'type': serial_responses.ANSWER,
                 'command': serial_commands.SWITCH_LED_ON,
                 'status': serial_responses.OK_VALUE,
                 'led_number:': led_number,
                 'intensity': led_intensity
                 }))
        elif command == serial_commands.SWITCH_LEDS_OFF:
            device.send(
                json.dumps(
                    {
                        'type': serial_responses.ANSWER,
                        'command': serial_commands.SWITCH_LEDS_OFF,
                        'status': serial_responses.OK_VALUE
                    }
                )
            )
        elif command == serial_commands.BEEP:
            device.send(json.dumps(
                {
                    'type': serial_responses.ANSWER,
                    'command': serial_commands.BEEP,
                    'status': serial_responses.OK_VALUE
                }
            ))
        elif command == serial_commands.READ_PHOTODIODE_VALUES:
            integration_time = int(tokens[1])
            device.send(json.dumps(
                {'type': serial_responses.ANSWER,
                 'status': serial_responses.OK_VALUE,
                 'command': 'reading',
                 'integration_time': integration_time
                 }))
            device.send(json.dumps(
                {'type': serial_responses.NEW_READING,
                 'status': serial_responses.OK_VALUE,
                 'photodiode_1': 3700,
                 'photodiode_2': 3710
                 }))
        elif command == serial_commands.SET_SAMPLE_TEMPERATURE:
            user_desired_temperature = float(tokens[1])
            system_target_temperature = user_desired_temperature + 1 if \
                user_desired_temperature > current_temperature else \
                user_desired_temperature - 1
            peltier_mode = 'warm' if \
                user_desired_temperature > current_temperature else 'cool'
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': serial_commands.SET_SAMPLE_TEMPERATURE,
                'status': serial_responses.OK_VALUE,
                'user_desired_temperature': user_desired_temperature
            }))
            delta = -.5 if user_desired_temperature < current_temperature else \
                .5
            while user_desired_temperature != current_temperature:
                eventlet.sleep(0.3)
                current_temperature = current_temperature + delta
                device.send(json.dumps(
                    {'type': 'temperature_changed',
                     'status': serial_responses.OK_VALUE,
                     'temperature': current_temperature,
                     'user_desired_temperature': user_desired_temperature,
                     'system_target_temperature': system_target_temperature,
                     'peltier_mode': peltier_mode,
                     'peltier_period': 25
                     }
                ))
            device.send(json.dumps(
                {'type': 'temperature_reached',
                 'temperature': float(current_temperature),
                 'user_desired_temperature': user_desired_temperature}
            ))
        elif command == serial_commands.SWITCH_PUMP_ON:
            steps = int(tokens[1])
            speed = int(tokens[2])
            direction = tokens[3]
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': serial_commands.SWITCH_PUMP_ON,
                'status': serial_responses.OK_VALUE,
                'steps': steps,
                'speed': speed,
                'direction': direction
            }))
            pending_steps = steps
            while pending_steps > 0:
                eventlet.sleep(.1)
                pending_steps -= speed
                device.send(
                    json.dumps(
                        {
                            'type': 'pump_progress', 'status': serial_responses.OK_VALUE,
                            'pending_steps': pending_steps, 'total_steps': steps
                        }
                    )
                )
            device.send(json.dumps({'type': 'switch_pump_on_done'}))
        elif command == serial_commands.SWITCH_PUMP_OFF:
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': serial_commands.SWITCH_PUMP_OFF,
                'status': serial_responses.OK_VALUE,
            }))
        elif command == serial_commands.GET_CURRENT_DATE_TIME:
            current_datetime = datetime.datetime.now()
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': serial_commands.GET_CURRENT_DATE_TIME,
                'status': serial_responses.OK_VALUE,
            }))
            device.send(json.dumps({
                'type': serial_responses.CURRENT_DATETIME_FETCHED,
                'year': current_datetime.year,
                'month': current_datetime.month,
                'day': current_datetime.day,
                'hour': current_datetime.hour,
                'minutes': current_datetime.minute
            }))
        elif command == serial_commands.SET_DATE_TIME:
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': serial_commands.SET_DATE_TIME,
                'status': serial_responses.OK_VALUE,
            }))
        elif command == 'halt':
            device.send(json.dumps({
                'type': serial_responses.ANSWER,
                'command': 'halt',
                'status': serial_responses.OK_VALUE,
            }))
        elif command == serial_commands.GET_FIRMWARE_VERSION:
            device.send(json.dumps(
                {
                    'type': serial_responses.FW_VERSION_FETCHED,
                    'status': serial_responses.OK_VALUE,
                    'version': FAKE_PHOTOMETER_VERSION
                }
            ))
        elif command == serial_commands.GET_PELTIER_FAN_SPEED:
            device.send(json.dumps(
                {
                    'type': serial_responses.PELTIER_FAN_SPEED_FETCHED,
                    'status': serial_responses.OK_VALUE,
                    'speed': 100
                }
            ))
        elif command == serial_commands.DEVICE_STATUS:
            device.send(json.dumps(
                {
                    'type': serial_responses.DEVICE_STATUS,
                    'firmware_version': 'an-infamous-string.with.pipline-info',
                    'code_vcs_sha': CURRENT_VERSION_FIRMWARE_COMMIT_ID,
                    'build_date': '1981-01-05 06:39:42',
                    'board_temperature': '0.0',
                    'sample_temperature': '36.9',
                    'peltier_period': 11,
                    'peltier_mode': 'warming',
                    'temperature_control_status': 'on',
                    'cpu_fan_pwm': 90,
                    'peltier_fan_pwm': 0,
                    'sys_fan_pwm': 90,
                    'photodiodes_shifted': False,
                    'photodiode_shifted_test_channel_1': 49821,
                    'photodiode_shifted_test_channel_2': 49500
                }
            ))
        else:
            logger.error(f'Unknown command: {message}')
            device.send(json.dumps(
                {
                    'type': serial_responses.ANSWER, 'status': serial_responses.FAIL_VALUE,
                    'message': f'Command  {message} not found'
                }
            ))
