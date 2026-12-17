import inspect
from typing import TypeVar

from common.cqrs.effects import Command, Event


def __is_a_valid_handler_for(effect_type: TypeVar, method):
    parameters = list(inspect.signature(method).parameters.items())
    if len(parameters) != 3:
        return False
    type_of_second_parameter = parameters[2][1].annotation
    return issubclass(type_of_second_parameter, effect_type)


def __type_of_the_handled_effect(effect_type: TypeVar, method):
    parameters = list(inspect.signature(method).parameters.items())
    result = [parameter[1].annotation for parameter in parameters if issubclass(parameter[1].annotation, effect_type)]
    if len(result) > 1:
        raise ValueError(f'Method {method[0]} has more than one parameter inheriting {effect_type}]')
    return result[0]


def __find_handlers_that_accept_a(effect_type: TypeVar, a_handler_class: TypeVar):
    methods = inspect.getmembers(a_handler_class, predicate=inspect.isfunction)
    return [(name, __type_of_the_handled_effect(effect_type, reference)) for name, reference in methods if
            __is_a_valid_handler_for(effect_type, reference)]


def build_command_handler_list(target_class):
    return __find_handlers_that_accept_a(Command, target_class)


def build_event_handler_list(target_class):
    return __find_handlers_that_accept_a(Event, target_class)
