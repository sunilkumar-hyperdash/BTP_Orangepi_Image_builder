import traceback
from typing import TypeVar, Type, List, cast, Tuple

from injector import Injector
from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.effects import Event, Command, Effect
from common.cqrs.error.application_error_handler import publish_application_error
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.register_handlers_by_polypie_functions import \
    build_polypie_command_handler_list, build_polypie_event_handler_list
from common.cqrs.sagas.end_saga import EndSaga
from common.cqrs.sagas.saga_effect import SagaEffect
from common.cqrs.sagas.saga_states_repository import SagaStatesRepository


class UnkownEffectType(Exception):
    pass


logger = get_logger(__name__)

T = TypeVar('T')
SS = TypeVar('SS')
S = TypeVar('S')


def __handle_saga_related_effects(effects: List[SagaEffect],
                                  saga_service: Type[S],
                                  saga_state_type: Type[SS],
                                  saga_state_repository: SagaStatesRepository):
    for effect in effects:
        if not issubclass(effect.__class__, SagaEffect):
            continue
        if effect.__class__ == EndSaga:
            saga_state_repository.save(saga_service, saga_state_type())
    return []


def __build_clean_state(saga_state_type: Type[SS]):
    return saga_state_type()


def build_local_saga_effect_handler(injector: Injector,
                                    effect_type: Type[T],
                                    saga_service: Type[S],
                                    saga_state_type: Type[SS],
                                    event_bus: EventBus,
                                    command_bus: CommandBus,
                                    handler_name: str = None):
    def handler(effect: effect_type):
        state = None
        try:
            service = injector.get(saga_service)
            saga_state_repository = injector.get(SagaStatesRepository)
            state = saga_state_repository.state(saga_service)

            if state is None:
                state = __build_clean_state(saga_state_type)

            # logger.debug(f"{saga_service}: fetching state: {state}")
            if handler_name:
                effect_handler = getattr(service, handler_name)
                state, effects = effect_handler(state, effect)
            else:
                state, effects = service.handle(state, effect)

            # logger.debug(f"{saga_service}: saving state: {state}")
            saga_state_repository.save(saga_service, state)
            saga_effects, bus_effects = select_saga_effects(
                filter_none(effects)
            )
            bus_effects += __handle_saga_related_effects(saga_effects,
                                                         saga_service,
                                                         saga_state_type,
                                                         saga_state_repository)
            if bus_effects is not None:
                for effect in bus_effects:
                    if issubclass(effect.__class__, Event):
                        logger.debug(
                            f"{saga_service}: publishing effect: {effect}"
                        )
                        event_bus.publish([cast(Event, effect)])
                    elif issubclass(effect.__class__, Command):
                        command_bus.handle(cast(Command, effect))
                    else:
                        raise UnkownEffectType(
                            f'Effect {effect} can not be handled as it is not '
                            f'a command or an event'
                        )
        except Exception as err:
            logger_message = f"An exception occurred: {err} while processing " \
                             f"'{effect}'\n {traceback.format_exc()}"
            publish_application_error(logger_message, err, event_bus)

    return {'effect_type': effect_type, 'callback': handler}


def build_local_projection_effect_handler(injector: Injector, effect_type: Type,
                                          a_service: Type[T],
                                          event_bus: EventBus,
                                          command_bus: CommandBus,
                                          handler_name: str = None):
    def handler(effect: effect_type):
        service = injector.get(a_service)
        effects = []
        logger.trace("%s handling %s", service.__class__, effect.__class__)

        try:
            if handler_name:
                effect_handler = getattr(service, handler_name)
                effects = effect_handler(effect)
            else:
                effects = service.handle(effect)

        except Exception as err:

            logger_message = f"An exception occurred: {err} while processing '{effect}'\n {traceback.format_exc()}"
            publish_application_error(logger_message, err, event_bus)

        if effects is not None:
            for effect in filter_none(effects):
                if issubclass(effect.__class__, Event):
                    logger.debug("%s: publishing effect: %s", service, effect)
                    event_bus.publish([effect])
                elif issubclass(effect.__class__, Command):
                    command_bus.handle(effect)
                else:
                    raise UnkownEffectType(
                        f'Effect {effect} can not be handled as it is not '
                        f'a command or an event'
                    )

    return {'effect_type': effect_type, 'callback': handler}


def __get_method(fully_qualified_method_name: str):
    return fully_qualified_method_name.split('.')[-1]


def register_local_saga_effect_handlers(injector: Injector,
                                        saga_service: Type[S],
                                        saga_state_type: Type[SS],
                                        event_bus: EventBus,
                                        command_bus: CommandBus):
    command_bus.register_multiple(
        [
            build_local_saga_effect_handler(
                injector, effect_type, saga_service, saga_state_type, event_bus,
                command_bus, __get_method(handler_method_name)
            ) for handler_method_name, effect_type, *_ in
            build_polypie_command_handler_list(saga_service)
        ]
    )
    event_bus.subscribe_multiple(
        [
            build_local_saga_effect_handler(
                injector, effect_type, saga_service, saga_state_type, event_bus,
                command_bus, __get_method(handler_method_name)
            ) for handler_method_name, effect_type, *_ in
            build_polypie_event_handler_list(saga_service)
        ]
    )


def register_local_projection_effect_handlers(injector: Injector,
                                              service: Type[T],
                                              event_bus: EventBus,
                                              command_bus: CommandBus):
    command_bus.register_multiple(
        [
            build_local_projection_effect_handler(
                injector, effect_type, service, event_bus, command_bus,
                __get_method(handler_method_name)
            ) for handler_method_name, effect_type, *_ in
            build_polypie_command_handler_list(service)
        ]
    )
    event_bus.subscribe_multiple(
        [
            build_local_projection_effect_handler(
                injector, effect_type, service, event_bus, command_bus,
                __get_method(handler_method_name)
            ) for handler_method_name, effect_type, *_ in
            build_polypie_event_handler_list(service)
        ]
    )


def filter_none(effects: List[Effect]) -> List[Effect]:
    return list(filter(lambda e: e is not None, effects))


def select_saga_effects(effects: List[Effect]) -> \
        Tuple[List[SagaEffect], List[Effect]]:
    saga_effects: List[SagaEffect] = []
    bus_effects = []
    for effect in effects:
        if issubclass(effect.__class__, SagaEffect):
            saga_effects.append(cast(SagaEffect, effect))
        else:
            bus_effects.append(effect)
    return saga_effects, bus_effects
