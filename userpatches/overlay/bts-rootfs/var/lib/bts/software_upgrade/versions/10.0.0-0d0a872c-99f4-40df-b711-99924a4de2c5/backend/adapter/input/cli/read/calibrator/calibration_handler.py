import sys
import time

from adapter.input.cli.cli_config import DEFAULT_SECONDS_BETWEEN_MEASURES
from adapter.input.cli.cli_device import connect_to_device, wait_for_reading, perform_a_dark_reading
from adapter.internal.device.client.device_client import DeviceClient
from common.get_injector import get_injector
from domain.constants.leds import CalibrationAdusTarget
from domain.device.parameters.device_parameters import DeviceParameters
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.technique.baseline.calibrator.calibrate_to_980k import CalibrateTo980k
from domain.device.read.technique.baseline.calibrator.calibrate_to_variable_counts import CalibrateToVariableCounts, \
    INITIAL_INTEGRATION_TIME_IN_MICROSECONDS, INITIAL_LED_INTENSITY
from domain.device.read.technique.baseline.calibrator.calibrator import CalibrationMode

injector = get_injector()


def calibrate_all(arguments):
    device_client = connect_to_device(arguments)
    device_parameters = injector.get(DeviceParametersProvider).provide()
    print('led_number:led_intensity:integration_time:photodiode_1:photodiode_2:ratio:sequence:mode')
    calibrator = CalibrateTo980k()
    for led_number in range(0, 8):
        integration_time = __get_led_integration_time(led_number, device_parameters)
        intensity = __get_led_intensity(led_number, device_parameters)
        reading = __calibrate_one_led(device_client, integration_time, intensity, led_number, calibrator)
        __print_calibration_reading_values(led_number, reading)


def calibrate_all_fine(arguments):
    device_client = connect_to_device(arguments)
    calibrator = CalibrateToVariableCounts()
    for led_number in range(0, 8):
        target_counts = int(arguments['<target_counts>'])
        reading = __calibrate_fine_one_led(device_client, led_number, target_counts, calibrator)
        __print_calibration_reading_values(led_number, reading)


def calibrate(arguments):
    device_client = connect_to_device(arguments)
    integration_time = int(arguments['<start_integration_time>'])
    led_intensity = int(arguments['<start_led_intensity>'])
    led_number = int(arguments['<led_number>'])
    calibrator = CalibrateTo980k()
    print('led_number:led_intensity:integration_time:photodiode_1:photodiode_2:ratio:sequence:mode')
    reading = __calibrate_one_led(device_client, integration_time, led_intensity, led_number, calibrator)
    __print_calibration_reading_values(led_number, reading)


def calibrate_fine(arguments):
    device_client = connect_to_device(arguments)
    led_number = int(arguments['<led_number>'])
    target_counts = int(arguments['<target_counts>'])
    calibrator = CalibrateToVariableCounts()
    reading = __calibrate_fine_one_led(device_client, led_number, target_counts, calibrator)
    __print_calibration_reading_values(led_number, reading)


def dark_reading_calibration(arguments):
    device_client = connect_to_device(arguments)
    print('integration_time:photodiode_1:photodiode_2:ratio')
    while True:
        for integration_time in [5, 20, 500]:
            reading = perform_a_dark_reading(device_client, integration_time)
            print('%d:%d:%d:%.2f' % (integration_time, reading.photodiode_1, reading.photodiode_2,
                                     round(reading.photodiode_2 / reading.photodiode_1, 2)))
            sys.stdout.flush()
        if not arguments['--continuous']:
            break
        time.sleep(DEFAULT_SECONDS_BETWEEN_MEASURES)


# region Calibrate to 980k
def __calibrate_one_led(device_client, integration_time, led_intensity, led_number, calibrator):
    calibration_sequence = []
    calibration_mode = CalibrationMode.COARSE
    iterations = 0
    done = False
    reading = {}
    print('calibrate_one_led:led_number:led_intensity:integration_time:mode:sequence:iterations:'
          'reading-photo1:reading-photo2')
    while not done:
        device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                    led_number=led_number)
        reading = wait_for_reading(integration_time=integration_time, led_intensity=led_intensity,
                                   led_number=led_number)
        print('*:%d:%d:%d:%s:%s:%d:%d:%d' % (
            led_number,
            led_intensity,
            integration_time,
            calibration_mode,
            calibration_sequence,
            iterations,
            reading.photodiode_1,
            reading.photodiode_2
        ))
        done, integration_time, led_intensity, calibration_sequence, calibration_mode, iterations = \
            calibrator.calibrate(CalibrationAdusTarget.To980.value, reading,
                                 calibration_sequence, calibration_mode, iterations)
    return reading


def __print_calibration_reading_values(led_number, reading):
    print('%d:%d:%d:%d:%d:%.2f' % (
        led_number,
        reading.parameters.intensity,
        reading.parameters.integration_time,
        reading.photodiode_1,
        reading.photodiode_2,
        round(reading.photodiode_2 / reading.photodiode_1, 2)))


# region led setup

def __get_led_setup(led_number, device_parameters: DeviceParameters):
    return next(filter(lambda led_setup: led_setup.parameters.led_number == led_number, device_parameters.led_setup))


def __get_led_integration_time(led_number, device_parameters: DeviceParameters) -> int:
    return __get_led_setup(led_number, device_parameters).parameters.integration_time


def __get_led_intensity(led_number, device_parameters: DeviceParameters) -> int:
    return __get_led_setup(led_number, device_parameters).parameters.intensity


# endregion
# endregion


# region Calibrate to variable k
def __calibrate_fine_one_led(device_client, led_number, target_counts, calibrator):
    photodiode_1_readings = {}
    calibration_mode = CalibrationMode.COARSE
    iterations = 0
    done = False

    print('led_number:led_intensity:integration_time:photodiode_1:photodiode_2:sequence:mode')

    reading = __get_dark_reading_measure(device_client, 2)
    # we assume that the dark reading is done with zero integration time
    photodiode_1_readings[0] = reading.photodiode_1
    print(reading.parameters.led_number,
          reading.parameters.intensity,
          reading.parameters.integration_time,
          reading.photodiode_1,
          reading.photodiode_2,
          photodiode_1_readings,
          calibration_mode)

    integration_time = INITIAL_INTEGRATION_TIME_IN_MICROSECONDS
    led_intensity = INITIAL_LED_INTENSITY

    while not done:
        reading = __get_reading_measure(device_client, led_number, integration_time, led_intensity)

        done, integration_time, led_intensity, photodiode_1_readings, calibration_mode, iterations = \
            calibrator.calibrate(target_counts, reading, photodiode_1_readings, calibration_mode, iterations)
        print(reading.parameters.led_number,
              reading.parameters.intensity,
              reading.parameters.integration_time,
              reading.photodiode_1,
              reading.photodiode_2,
              photodiode_1_readings,
              calibration_mode)

    return reading


def __get_dark_reading_measure(device_client: DeviceClient, integration_time: int):
    device_client.new_reading(integration_time)
    return wait_for_reading(-1, 0, integration_time=integration_time)


def __get_reading_measure(device_client: DeviceClient, led_number: int, integration_time: int, led_intensity: int):
    device_client.light_reading(integration_time=integration_time, led_intensity=led_intensity,
                                led_number=led_number)
    return wait_for_reading(integration_time=integration_time, led_intensity=led_intensity, led_number=led_number)


# end region
