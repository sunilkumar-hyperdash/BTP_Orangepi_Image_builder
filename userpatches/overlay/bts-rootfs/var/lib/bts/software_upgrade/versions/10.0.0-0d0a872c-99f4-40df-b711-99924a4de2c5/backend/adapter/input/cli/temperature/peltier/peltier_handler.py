from adapter.input.cli.cli_device import connect_to_device, wait_for
from adapter.internal.device.client import serial_responses


def set_peltier_fan_pwm(arguments):
    device_client = connect_to_device(arguments)
    device_client.set_peltier_fan_pwm(int(arguments['<percentage>']))
    wait_for(serial_responses.ANSWER)


def get_peltier_fan_speed(arguments):
    device_client = connect_to_device(arguments)
    device_client.get_peltier_fan_speed()
    wait_for(serial_responses.PELTIER_FAN_SPEED_FETCHED)
