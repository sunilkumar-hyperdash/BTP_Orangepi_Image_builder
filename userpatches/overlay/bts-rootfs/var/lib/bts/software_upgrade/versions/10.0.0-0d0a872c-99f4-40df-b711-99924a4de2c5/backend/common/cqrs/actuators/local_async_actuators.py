from typing import Type

import eventlet
from injector import Injector

from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.command_bus.infrastructure.local_command_handler import \
    build_local_command_handler_without_repository
from common.cqrs.effects import Command
from common.cqrs.event_bus.domain.event_bus import EventBus


def build_local_async_actuator(injector: Injector, command_type: Type[Command], service_type: Type,
                               event_bus: EventBus, command_bus: CommandBus):
    config = injector.get(PhotometerConfig)
    sync_handler = build_local_command_handler_without_repository(
        injector, command_type, service_type, event_bus, command_bus
    )["callback"]

    def async_handler(command: command_type):
        eventlet.spawn(lambda: sync_handler(command))

    return {"effect_type": command_type, "callback": async_handler if not config.is_running_tests else sync_handler}
