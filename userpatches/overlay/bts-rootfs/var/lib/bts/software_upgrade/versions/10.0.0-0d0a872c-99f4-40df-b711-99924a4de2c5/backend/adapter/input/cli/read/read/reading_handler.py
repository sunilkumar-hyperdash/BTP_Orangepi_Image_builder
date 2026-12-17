import sys

from adapter.input.cli.cli_config import DEFAULT_SECONDS_BETWEEN_MEASURES
from adapter.input.cli.cli_device import connect_to_device, wait_for_reading, perform_a_dark_reading, wait_for
import time

from adapter.internal.device.client import serial_responses
from common.get_injector import get_injector

injector = get_injector()


def light_reading(arguments):
    device_client = connect_to_device(arguments)
    integration_time = int(arguments['<integration_time>'])
    led_intensity = int(arguments['<led_intensity>'])
    led_number = int(arguments['<led_number>'])

    time_between_measures = __get_time_between_measures(arguments)
    number_of_measures = __get_number_of_measures(arguments)

    print('led_number:led_intensity:integration_time:photodiode_1:photodiode_2:ratio')
    sys.stdout.flush()
    while True:
        device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                    led_number=led_number)
        reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                   led_number=led_number)
        print('%d:%d:%d:%d:%d:%.2f' % (
            led_number, led_intensity, integration_time, reading.photodiode_1, reading.photodiode_2,
            round(reading.photodiode_2 / reading.photodiode_1, 2)))
        sys.stdout.flush()
        if '--count' in arguments:
            number_of_measures -= 1
        if __is_end_of_measures(number_of_measures, arguments):
            break
        time.sleep(time_between_measures)


def dark_reading(arguments):
    device_client = connect_to_device(arguments)
    integration_time = int(arguments['<integration_time>'])

    time_between_measures = __get_time_between_measures(arguments)
    number_of_measures = __get_number_of_measures(arguments)

    print('integration_time:photodiode_1:photodiode_2:ratio')
    while True:
        reading = perform_a_dark_reading(device_client, integration_time)
        print('%d:%d:%d:%.2f' % (
            integration_time, reading.photodiode_1, reading.photodiode_2,
            0 if reading.photodiode_1 == 0 else round(reading.photodiode_2 / reading.photodiode_1, 2)))
        sys.stdout.flush()
        if '--count' in arguments:
            number_of_measures -= 1
        if __is_end_of_measures(number_of_measures, arguments):
            break
        time.sleep(time_between_measures)


def switch_led_on(arguments):
    device_client = connect_to_device(arguments)
    device_client.switch_led_on(sys.argv[2], sys.argv[3])


def switch_leds_off(arguments):
    device_client = connect_to_device(arguments)
    device_client.switch_leds_off()


def read_photodiode_values(arguments):
    device_client = connect_to_device(arguments)
    device_client.new_reading(sys.argv[2])
    wait_for(serial_responses.NEW_READING)


def __get_time_between_measures(arguments) -> float:
    if arguments['--delay'] is not None:
        return float(arguments['--delay'])
    else:
        return DEFAULT_SECONDS_BETWEEN_MEASURES


def __get_number_of_measures(arguments) -> int:
    number_of_measures = 1
    if arguments['--count'] is not None:
        number_of_measures = int(arguments['--count'])
    return number_of_measures


def __is_end_of_measures(number_of_measures: int, arguments) -> bool:
    return number_of_measures == 0 and not arguments['--continuous']
