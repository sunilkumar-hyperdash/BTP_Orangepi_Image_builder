import abc
from typing import List, TypeVar, Callable, Dict

from common.cqrs.effects import Event


class EventBus(abc.ABC):
    @abc.abstractmethod
    def publish(self, events: List[Event]):
        pass

    @abc.abstractmethod
    def subscribe(self, effect_type: TypeVar, callback: Callable) -> None:
        pass

    @abc.abstractmethod
    def subscribe_multiple(self, effects_and_handlers: List[Dict]) -> None:
        pass
