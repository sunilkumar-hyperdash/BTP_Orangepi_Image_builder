import json

from adapter.input.controller.controllers import socketio_app
from adapter.internal.device.listener.device_listener import TemporalFakeEvent
from adapter.output.logging.logger import get_logger
from apps.api.app.tools import firmware_events_to_ui
from common.cqrs.event_bus.domain.projection import Projection

logger = get_logger(__name__)


class FakeTemporalEventsToSocketIOBridge(Projection):
    def handle(self, event: TemporalFakeEvent):
        converted_event = firmware_events_to_ui(json.loads(event.contents))
        socketio_app.emit('action', converted_event, broadcast=True)
