from typing import TypeVar, Type, Callable, Dict, List, Optional

from injector import inject

from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.command_bus.infrastructure.exceptions import NoHandlerForCommand, AlreadyRegisteredCommand
from common.cqrs.effects import Command
from common.cqrs.sequential_bus.sequential_bus import SequentialBus

T = TypeVar('T', bound=Command)


class CommandBusFacade(CommandBus):
    @inject
    def __init__(self, sequential_bus: SequentialBus):
        self.__sequential_bus = sequential_bus

    def register(self, effect_type: Type[T], callback: Callable[[T], None],
                 handler_friendly_name: Optional[str] = None):
        if self.__sequential_bus.has_a_handler_for(effect_type):
            raise AlreadyRegisteredCommand(effect_type)
        else:
            self.__sequential_bus.register(effect_type, callback, handler_friendly_name)

    def handle(self, command: Command):
        if not self.__sequential_bus.has_a_handler_for(type(command)):
            raise NoHandlerForCommand(command)
        self.__sequential_bus.push(command)

    def register_multiple(self, effects_and_handlers: List[Dict[T, Callable[[T], None]]]) -> None:
        for handler in effects_and_handlers:
            self.register(**handler)
