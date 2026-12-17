from abc import ABC, abstractmethod
from typing import Optional, Union, List, TypeVar

from common.cqrs.effects import Effect

T = TypeVar('T')


class SequentialBusHook(ABC):
    @abstractmethod
    def begin_processing(self, effect: Effect):
        pass

    @abstractmethod
    def before_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    @abstractmethod
    def after_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    @abstractmethod
    def end_processing(self, effect: Effect):
        pass

    @abstractmethod
    def on_push(self, effect: Union[T, List[T]]):
        pass
