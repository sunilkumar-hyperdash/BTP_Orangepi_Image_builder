from adapter.input.controller.controllers import socketio_app
from adapter.output.logging.logger import get_logger
from apps.api.app.tools import camel_to_underscore, to_javascript
from adapter.output.ascustomdict import ascustomdict
from common.cqrs.effects import Event
from common.cqrs.event_bus.domain.projection import Projection

logger = get_logger(__name__)


class EventToSocketIOBridge(Projection):
    @staticmethod
    def _send_to_socket(event: Event):
        converted_event = {'type': camel_to_underscore(event.__class__.__name__).upper()[1:],
                           'payload': to_javascript(ascustomdict(event))}
        if 'type' in converted_event['payload']:
            del converted_event['payload']['type']
        socketio_app.emit('action', converted_event, broadcast=True)

    def handle(self, event: Event):
        return self._send_to_socket(event)
