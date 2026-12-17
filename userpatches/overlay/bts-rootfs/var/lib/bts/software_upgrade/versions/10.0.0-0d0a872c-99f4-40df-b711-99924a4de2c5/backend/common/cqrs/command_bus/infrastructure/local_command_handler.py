import traceback
from typing import Type, TypeVar

from injector import Injector

from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.effects import Event, Command
from common.cqrs.error.application_error_handler import add_application_error_effect
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.sagas.infrastructure.local_sagas import UnkownEffectType

logger = get_logger(__name__)
T = TypeVar('T')


def build_local_command_handler_without_repository(injector: Injector, command_type: Type[T], service_type: Type[T],
                                                   event_bus: EventBus, command_bus: CommandBus = None):
    def command_handler(command: T):
        effects = []
        service = injector.get(service_type)
        try:
            _, effects = service.execute(command)

        except Exception as err:
            logger_message = f"An exception occurred without repository: {err} while processing '{command}'\n {traceback.format_exc()}"
            effects = add_application_error_effect(logger_message, err, command, effects, service_type)

        if effects is not None:
            for effect in effects:
                if issubclass(effect.__class__, Event):
                    event_bus.publish([effect])
                elif issubclass(effect.__class__, Command):
                    if command_bus is None:
                        raise RuntimeError(
                            f'A command handler ({service}) is emitting commands ({effect}) but command bus is not supplied on registering.')
                    command_bus.handle(effect)
                else:
                    raise UnkownEffectType(f'Effect {effect} can not be handled as it is not a command or an event')

    return {'effect_type': command_type, 'callback': command_handler}


def build_local_command_handler(injector: Injector, command_type: Type[T], service_type: Type[T],
                                repository_type: Type[T], event_bus: EventBus, command_bus: CommandBus = None):
    def command_handler(command: command_type):
        service = injector.get(service_type)
        entity = None
        effects = []
        repository = injector.get(repository_type)

        try:
            entity, effects = service.execute(command)

        except Exception as err:
            logger_message = f"An exception occurred: {err} while processing '{command}'\n {traceback.format_exc()}"
            effects = add_application_error_effect(logger_message, err, command, effects, service_type)

        if entity is not None:
            repository.save(entity)

        if effects is not None:
            for effect in effects:
                if issubclass(effect.__class__, Event):
                    logger.debug(f"{service}: publishing effect: {effect}")
                    event_bus.publish([effect])
                elif issubclass(effect.__class__, Command):
                    if command_bus is None:
                        raise RuntimeError(
                            f'A command handler ({service}) is emitting commands ({effect}) but command bus is not supplied on registering.')
                    command_bus.handle(effect)
                else:
                    raise UnkownEffectType(f'Effect {effect} can not be handled as it is not a command or an event')

    return {'effect_type': command_type, 'callback': command_handler}
