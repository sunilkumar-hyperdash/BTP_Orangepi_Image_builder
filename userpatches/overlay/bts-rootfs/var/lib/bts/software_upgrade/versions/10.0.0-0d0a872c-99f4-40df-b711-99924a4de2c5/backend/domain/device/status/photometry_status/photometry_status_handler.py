from enum import Enum

from injector import inject, singleton

from typing import Dict, Union

from adapter.internal.device.client.device_client import DeviceClient
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from domain.device.status.photometry_status import PhotometryStatus
from domain.device.status.photometry_status.photometry_status_events import PhotometryStatusReceivedEvent, \
    PhotometryStatusReceivedTimeoutEvent, PhotometryStatusPublisherEvent
from domain.device.status.photometry_status.photometry_status_queries import PhotometryStatusQuery
from domain.scheduled_events import schedule_get_photometry_status_timeout


class PhotometryStatusHandlerState(Enum):
    INITIAL = 'PhotometryStatusQueryHandler.INITIAL'
    WAITING = 'PhotometryStatusQueryHandler.WAITING'


@singleton
class PhotometryStatusQueryHandler(QueryHandler):

    @inject
    def __init__(self, device: DeviceClient, command_bus: CommandBus):
        self.device = device
        self.command_bus = command_bus
        self.timeout_event_id = None
        self.handler_status = PhotometryStatusHandlerState.INITIAL
        self.timeout_key = None

    def execute(self, query: PhotometryStatusQuery) -> Dict:
        self.handler_status = PhotometryStatusHandlerState.WAITING
        self.timeout_key = schedule_get_photometry_status_timeout(self.command_bus)
        self.device.device_status()
        return {}

    @staticmethod
    def _photometry_status_received(timeout_key):
        events_to_publish = [
            PhotometryStatusPublisherEvent(photometry_status=PhotometryStatus.OK_STATUS),
            CancelScheduledEvents(key=timeout_key)
        ]
        return None, events_to_publish

    @staticmethod
    def _photometry_status_timed_out():
        events_to_publish = [
            PhotometryStatusPublisherEvent(photometry_status=PhotometryStatus.NO_OK_STATUS)
        ]
        return None, events_to_publish

    def handle(self, effect: Union[PhotometryStatusReceivedEvent, PhotometryStatusReceivedTimeoutEvent]):
        if self.handler_status != PhotometryStatusHandlerState.WAITING:
            return None
        self.handler_status = None
        if isinstance(effect, PhotometryStatusReceivedEvent):
            return self._photometry_status_received(self.timeout_key)
        if isinstance(effect, PhotometryStatusReceivedTimeoutEvent):
            return self._photometry_status_timed_out()
        raise AttributeError("Unknown effect in PhotometryStatusQueryHandler")
