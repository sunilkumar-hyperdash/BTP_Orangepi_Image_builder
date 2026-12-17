import abc
from typing import TypeVar, List, Dict

from common.cqrs.effects import Command


class CommandBus(abc.ABC):
    @abc.abstractmethod
    def handle(self, command: Command) -> None:
        pass

    @abc.abstractmethod
    def register(self, command_type: TypeVar, callback_type: TypeVar) -> None:
        pass

    @abc.abstractmethod
    def register_multiple(self, effects_and_handlers: List[Dict]) -> None:
        pass
