import queue
from typing import TypeVar, Type, Callable, List, Union, Optional

from adapter.output.logging.logger import get_logger
from common.cqrs.sequential_bus.sequential_bus_hook import SequentialBusHook

T = TypeVar('T')

logger = get_logger(__name__)

Hook = Union[Type[SequentialBusHook], SequentialBusHook]


class SequentialBus:
    def __init__(self, builder: Callable[[Type[T]], T] = lambda x: None):
        self.__builder = builder
        self.__hooks: List[SequentialBusHook] = []
        self.__handlers = {}
        self.__bus_items = queue.Queue()
        self.__hooks_instances = []

    def drain(self, block: bool = False) -> None:
        while not self.__bus_items.empty() or block:
            bus_item = self.__bus_items.get()
            current_item_type = type(bus_item)
            [hook.begin_processing(bus_item) for hook in self.__hooks_instances]
            if current_item_type in self.__handlers:
                for handler, human_friendly_name in self.__handlers[current_item_type]:
                    [hook.before_handler(bus_item, human_friendly_name) for hook in self.__hooks_instances]
                    handler(bus_item)
                    [hook.after_handler(bus_item, human_friendly_name) for hook in self.__hooks_instances]
            else:
                logger.trace(f'Unhandled bus item: {bus_item}')
            [hook.end_processing(bus_item) for hook in self.__hooks_instances]
            self.__bus_items.task_done()

    def register(self, bus_item_type: Type[T], handler: Callable[[T], None], human_friendly_name: Optional[str] = None):
        handler_payload = (handler, human_friendly_name)
        if bus_item_type in self.__handlers:
            self.__handlers[bus_item_type].append(handler_payload)
        else:
            self.__handlers[bus_item_type] = [handler_payload]

    def push(self, bus_items: Union[T, List[T]]):
        [hook.on_push(bus_items) for hook in self.__hooks_instances]
        if isinstance(bus_items, List):
            [self.__bus_items.put(bus_item) for bus_item in bus_items]
        else:
            self.__bus_items.put(bus_items)

    def has_a_handler_for(self, command_type: Type[T]):
        return command_type in self.__handlers

    def register_hook(self, hook: Hook):
        self.__hooks.append(hook)
        self.__hooks_instances.append(self.__build_instance(hook))

    def __build_instance(self, hook: Hook):
        if isinstance(hook, Type):
            return self.__builder(hook)
        else:
            return hook

    def reset(self):
        self.__bus_items.queue.clear()
