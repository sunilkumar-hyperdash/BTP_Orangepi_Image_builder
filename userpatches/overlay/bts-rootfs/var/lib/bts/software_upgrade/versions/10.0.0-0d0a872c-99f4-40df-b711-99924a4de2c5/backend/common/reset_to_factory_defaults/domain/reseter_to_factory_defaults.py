from abc import ABC

from common.cqrs.command_bus.domain.command_handler import CommandHandler


class ReseterToFactoryDefaults(CommandHandler, ABC):
    pass
