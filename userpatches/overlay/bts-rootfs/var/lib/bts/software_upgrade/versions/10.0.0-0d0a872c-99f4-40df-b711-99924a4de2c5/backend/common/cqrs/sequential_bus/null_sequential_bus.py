from typing import TypeVar, Type, Callable, Optional

from adapter.output.logging.logger import get_logger
from common.cqrs.sequential_bus.sequential_bus import SequentialBus

T = TypeVar('T')

logger = get_logger(__name__)


class NullSequentialBus(SequentialBus):
    def __init__(self, builder: Callable[[Type[T]], T] = lambda x: None):
        super().__init__(builder)

    def drain(self, block: bool = False) -> None:
        pass

    def register(self, bus_item_type: Type[T], handler: Callable[[T], None], human_friendly_name: Optional[str] = None):
        pass

    def has_a_handler_for(self, command_type: Type[T]):
        return True
