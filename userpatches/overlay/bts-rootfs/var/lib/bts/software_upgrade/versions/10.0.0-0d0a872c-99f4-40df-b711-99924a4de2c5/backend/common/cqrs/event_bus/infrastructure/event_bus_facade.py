import traceback
from typing import TypeVar, Type, Callable, List, Dict, Optional

from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Event
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.sequential_bus.sequential_bus import SequentialBus

T = TypeVar('T', bound=Event)

logger = get_logger(__name__)


class EventBusFacade(EventBus):
    @inject
    def __init__(self, sequential_bus: SequentialBus, test_mode: bool = False):
        self.__sequential_bus = sequential_bus
        self.__is_test_mode = test_mode

    def publish(self, events: List[Event]):
        self.__sequential_bus.push(events)

    def subscribe(self, effect_type: Type[T], callback: Callable, handler_friendly_name: Optional[str] = None) -> None:
        def event_handler(bus_item: Event):
            try:
                callback(bus_item)
            except Exception as e:
                logger.error(f'{e.__str__()}\n{traceback.format_exc()}')
                self.__sequential_bus.push(ApplicationErrorOccurred(f'{e.__str__()}',
                                                                    code=ApplicationErrorCodes.INTERNAL_ERROR,
                                                                    effect=bus_item.__str__(),
                                                                    handler=str(callback)))
                if self.__is_test_mode:
                    raise e

        self.__sequential_bus.register(effect_type, event_handler, handler_friendly_name)

    def subscribe_multiple(self, effects_and_handlers: List[Dict]) -> None:
        [self.subscribe(**handler) for handler in effects_and_handlers]
