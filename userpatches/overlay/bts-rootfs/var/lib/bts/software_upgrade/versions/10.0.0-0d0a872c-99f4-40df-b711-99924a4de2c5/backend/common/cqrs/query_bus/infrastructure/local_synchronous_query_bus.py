from typing import TypeVar, Callable, List, Type

from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.exceptions import AlreadyRegisteredQuery, NoHandlerForQuery
from common.cqrs.query_bus.domain.query_bus import QueryBus
from common.cqrs.sequential_bus.sequential_bus import Hook
from common.cqrs.sequential_bus.sequential_bus_hook import SequentialBusHook

logger = get_logger(__name__)

T = TypeVar('T')


class LocalSynchronousQueryBus(QueryBus):
    def __init__(self, builder: Callable[[Type[T]], T] = lambda x: None):
        self.__builder = builder
        self.handlers = {}
        self.__hooks: List[SequentialBusHook] = []

    def register(self, effect_type: TypeVar, callback: Callable) -> None:
        if effect_type not in self.handlers:
            self.handlers[effect_type] = callback
        else:
            raise AlreadyRegisteredQuery(f"A query handler for {effect_type} is already registered")

    def handle(self, query) -> T:
        hooks_instances = [self.__build_instance(hook) for hook in self.__hooks]
        query_type = type(query)
        logger.debug("Query: %s", query)
        if query_type in self.handlers:
            [hook.begin_processing(query) for hook in hooks_instances]
            return self.handlers[query_type].__call__(query)
        else:
            raise NoHandlerForQuery(f"Could not find a handler for query {query_type}")

    def register_hook(self, hook: Hook):
        self.__hooks.append(hook)

    def __build_instance(self, hook: Hook):
        if isinstance(hook, Type):
            return self.__builder(hook)
        else:
            return hook
