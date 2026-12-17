from abc import abstractmethod
from typing import List, Tuple

from common.cqrs.command_bus.domain.command_handler import CommandHandler
from common.cqrs.effects import Command, Effect


class Actuator(CommandHandler):
    @abstractmethod
    def execute(self, effect: Command) -> Tuple[None, List[Effect]]:
        pass
