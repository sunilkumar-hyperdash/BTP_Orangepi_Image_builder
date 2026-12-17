import threading
from datetime import datetime
from typing import List, Optional

from adapter.input.cli import cli_config
from adapter.input.cli.cli_config import SERIAL_PATH
from adapter.internal.device.client import serial_responses
from adapter.internal.device.client.device_client import DeviceClient
from adapter.internal.device.client.fake_photometer import fake_photometer
from adapter.internal.device.client.serial.FakeSerial import FakeSerial
from adapter.internal.device.client.serial.RealSerial import RealSerial
from apps.api.config.photometer_config import PhotometerConfig
from common.get_injector import get_injector
from common.serial.serial import Serial
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


def connect_to_device(arguments):
    serial = __get_serial(arguments)
    device_client = DeviceClient(serial)
    listener = threading.Thread(target=device_listener, args=(device_client,), daemon=True)
    listener.start()
    return device_client


def __get_serial(arguments) -> Serial:
    device_argument = arguments.get('--device')
    if not device_argument:
        return RealSerial(serial_path=SERIAL_PATH)

    if device_argument != 'fake':
        print(f'Cli connecting to device. Opening {device_argument}')
        return RealSerial(serial_path=device_argument)

    injector = get_injector()
    config = injector.get(PhotometerConfig)
    photometer = threading.Thread(target=fake_photometer, args=(config,), daemon=True)
    photometer.start()
    return FakeSerial('API')


def device_listener(client: DeviceClient):
    while True:
        event = client.listen_for_events()
        if event is None:
            continue
        if event['type'] in cli_config.interesting_events or cli_config.isDebugging:
            print(f'->> {event}')
        if event['type'] == cli_config.waiting_for:
            if event['type'] == serial_responses.NEW_READING:
                cli_config.photodiode_1 = event['photodiode_1']
                cli_config.photodiode_2 = event['photodiode_2']
            cli_config.waiting_for_lock.set()


def wait_for_reading(led_number: int, led_intensity: int, integration_time: int, ) -> MonoChromaticLightReading:
    cli_config.waiting_for = serial_responses.NEW_READING
    cli_config.waiting_for_lock.clear()
    cli_config.waiting_for_lock.wait()
    return MonoChromaticLightReading(parameters=LedReadingParameters(led_number=led_number,
                                                                     intensity=led_intensity,
                                                                     integration_time=integration_time),
                                     photodiode_1=cli_config.photodiode_1,
                                     photodiode_2=cli_config.photodiode_2,
                                     occurred_at=datetime.now())


def wait_for(event_name: str,
             other_interesting_events: Optional[List[str]] = None,
             include_waited_event: Optional[bool] = True) -> None:
    if other_interesting_events is None:
        other_interesting_events = []
    cli_config.waiting_for = event_name
    cli_config.interesting_events = other_interesting_events
    if include_waited_event:
        cli_config.interesting_events.append(event_name)
    cli_config.waiting_for_lock.clear()
    cli_config.waiting_for_lock.wait()


def perform_a_dark_reading(device_client, integration_time):
    device_client.new_reading(integration_time)
    return wait_for_reading(-1, 0, integration_time=integration_time)
