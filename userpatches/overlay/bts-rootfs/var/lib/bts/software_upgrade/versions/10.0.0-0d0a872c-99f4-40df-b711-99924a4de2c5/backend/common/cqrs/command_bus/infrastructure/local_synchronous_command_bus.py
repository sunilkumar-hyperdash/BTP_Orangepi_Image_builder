from typing import TypeVar, Callable, List, Dict

from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.command_bus.infrastructure.exceptions import AlreadyRegisteredCommand, NoHandlerForCommand

logger = get_logger(__name__)


class LocalSynchronousCommandBus(CommandBus):
    def __init__(self):
        self.handlers = {}

    def register(self, effect_type: TypeVar, callback: Callable) -> None:
        if effect_type not in self.handlers:
            self.handlers[effect_type] = callback
        else:
            raise AlreadyRegisteredCommand(f"A command handler for {effect_type} is already registered")

    def register_multiple(self, effects_and_handlers: List[Dict]) -> None:
        [self.register(handler['effect_type'], handler['callback']) for handler in effects_and_handlers]

    def handle(self, command) -> None:
        command_type = type(command)
        logger.debug(f"Command: {command}")
        if command_type in self.handlers:
            self.handlers[command_type].__call__(command)
        else:
            raise NoHandlerForCommand(f"Could not find a handler for command {command_type}")
