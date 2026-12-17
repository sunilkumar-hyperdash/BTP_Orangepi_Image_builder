import json
import sys
from dataclasses import dataclass

from adapter.input.controller.custom_exception import CustomException
from adapter.internal.device.client import serial_responses
from adapter.internal.device.client.device_client import DeviceClient
from adapter.output.logging.logger import get_logger
from apps.api.app.api_type_hooks import TypeHooks
from apps.api.app.tools import hydrate_object, underscore_to_upper_camel
from common.cqrs.effects import Event
from common.cqrs.error.application_error_handler import publish_application_error, \
    is_communication_lost_with_photometer_error
from common.cqrs.event_bus.domain.event_bus import EventBus
from domain.device.operations.date_time.current_date_time_fetched import \
    CurrentDateTimeFetched
from domain.device.read.device.light_reading_timed_out import \
    LightReadingTimedOut
from domain.device.read.device.new_reading import NewReading
from domain.device.read.technique.sum_placing.pump_progress import PumpProgress
from domain.device.read.technique.sum_placing.switch_pump_on_done import \
    SwitchPumpOnDone
from domain.device.status.hardware_error_report import HardwareErrorReport
from domain.device.status.photometry_status.photometry_status_events import PhotometryStatusReceivedEvent
from domain.device.temperature.events.temperature_changed import TemperatureChanged
from domain.device.temperature.events.temperature_reached import TemperatureReached
from domain.fw_version.current_fw_version_fetched_event import \
    CurrentFWVersionFetchedEvent

logger = get_logger(__name__)


HYDRATE_FAKE_EVENTS = [
    'CURRENT_TEMPERATURE', 'END_HEATING', 'START_SIPPING', 'END_SIPPING',
    'START_POSITIONING', 'END_POSITIONING', 'START_STABILIZING',
    'END_STABILIZING', 'START_SAMPLING', 'NEW_READING', 'END_SAMPLING'
]


HYDRATE_MESSAGE__EVENT_OBJECT = {
    'CurrentDateTimeFetched': CurrentDateTimeFetched,
    'LightReadingTimedOut': LightReadingTimedOut,
    'NewReading': NewReading,
    'PumpProgress': PumpProgress,
    'SwitchPumpOnDone': SwitchPumpOnDone,
    'TemperatureReached': TemperatureReached,
    'TemperatureChanged': TemperatureChanged,
    'GetFwVersionFetched': CurrentFWVersionFetchedEvent,
    'HwErrorReport': HardwareErrorReport,
    'DeviceStatus': PhotometryStatusReceivedEvent
}


MESSAGES_TYPES_WITHOUT_EVENT = [serial_responses.ANSWER]


@dataclass
class TemporalFakeEvent:
    contents: str


def device_listener(device_client: DeviceClient, event_bus: EventBus,
                    type_hooks: TypeHooks):
    logger.info('Starting device listener')
    while True:
        try:
            event = device_client.listen_for_events(block=True)
        except CustomException as error:
            if is_communication_lost_with_photometer_error(error):
                publish_application_error(str(error), error, event_bus)
                continue

        logger.trace("Event received: %s", event)

        event_object = hydrate_event(type_hooks, event)

        if event_object is None:
            continue

        event_bus.publish([event_object])


def hydrate_event(type_hooks: TypeHooks, event) -> Event:
    if event['type'] in HYDRATE_FAKE_EVENTS:
        event_object = TemporalFakeEvent(contents=json.dumps(event))
    elif event['type'] in MESSAGES_TYPES_WITHOUT_EVENT:
        return None
    else:
        normalized_message_type = underscore_to_upper_camel(event['type'])
        try:
            object_type = HYDRATE_MESSAGE__EVENT_OBJECT[normalized_message_type]
        except KeyError:
            event_object = None
            logger.warning(f'Unknown message: {event}. ', sys.exc_info()[0])
        else:
            event_object = hydrate_object(type_hooks, object_type, event)
    return event_object
