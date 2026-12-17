from inspect import Parameter
from typing import Tuple, List, Type, Union, Callable, Dict

from common.cqrs.effects import Command, Event, Effect
from common.tools.array import flatten
from common.tools.typing import is_a_union


def get_handler_method_name(fqfn: str):
    return fqfn.split('.')[-1]


HumanReadableName = str
Arity = int
Position = int

HandlerList = List[Tuple[HumanReadableName, Type, Callable, List[Parameter], Position, Arity]]


def build_polypie_command_handler_list(target_class: Type) -> HandlerList:
    return __find_polypie_handlers_that_accept_a(Command, target_class)


def build_polypie_event_handler_list(target_class: Type) -> HandlerList:
    return __find_polypie_handlers_that_accept_a(Event, target_class)


def __is_sub_class(a_type: Union[Type, Union[Type]], of: Type) -> bool:
    if is_a_union(a_type):
        return any(t for t in a_type.__args__ if issubclass(t, of))
    else:
        return issubclass(a_type, of)


def __find_polypie_handlers_that_accept_a(effect_type: Type, target_class: Type) -> HandlerList:
    from polypie import _registry
    fqfns = __find_existing_method_names(target_class, _registry)

    if fqfns is None:
        raise RuntimeError(f"No polypie handler found for {effect_type} in {target_class}")
    methods = __find_methods_that_match_signatures(_registry, fqfns)
    complete_list_of_methods = __build_unique_handler_information(methods)

    return [(handler_name,
             parameter_type,
             handler,
             parameters,
             parameter_position,
             arity)
            for handler_name,
                handler,
                parameters,
                parameter_type,
                parameter_position,
                arity
            in complete_list_of_methods
            if __is_sub_class(parameter_type, of=effect_type)]


def __find_methods_that_match_signatures(registry, fqfns):
    method_signatures: List[str, List[Parameter], Callable] = list(
        {fqfn: registry.get(fqfn) for fqfn in fqfns}.items())
    methods = __explode_polypie_results(method_signatures)
    return methods


def __explode_unions(parameters: Type) -> List[Type]:
    if is_a_union(parameters):
        return list(parameters.__args__)
    else:
        return [parameters]


def __get_parameter_types(parameter_set: List[List[Parameter]]) -> List[Tuple[Type, Position, Arity]]:
    return flatten(__find_effect_and_explode_unions(parameters) for parameters in parameter_set)


def __find_effect_and_explode_unions(parameters: List[Parameter]) -> List[Tuple[Type, Position, Arity]]:
    effects, effect_position = __first_subclass_of(parameters, Effect)
    return [(effect, effect_position, len(parameters)) for effect in __explode_unions(effects)]


def __first_subclass_of(parameters: List[Parameter], superclass: Type) -> Tuple[Type, Position]:
    return next((parameter.annotation, position)
                for position, parameter in enumerate(parameters)
                if __is_sub_class(parameter.annotation, superclass))


def __build_unique_handler_information(methods):
    result = []
    handled_effects = []
    for handler_name, handler_callable, parameters in methods:
        for effect, effect_position, arity in __find_effect_and_explode_unions(parameters):
            if effect not in handled_effects:
                result.append((
                    handler_name,
                    handler_callable,
                    parameters,
                    effect,
                    effect_position,
                    arity
                ))
                handled_effects.append(effect)
    return result


def __explode_polypie_results(method_signatures):
    result = []
    for fqfn, handlers in method_signatures:
        for handler_and_parameters in list(handlers.items()):
            parameters = handler_and_parameters[0]
            handler_callable = handler_and_parameters[1]
            result.append((fqfn, handler_callable, parameters))
    return result


def __find_existing_method_names(target_class: Type, _registry: Dict) -> List[str]:
    existing_fqfn = []
    possible_fqfn = [f"{target_class.__module__}.{target_class.__name__}.handle",
                     f"{target_class.__module__}.{target_class.__name__}.execute"]
    for testing_fqfn in possible_fqfn:
        if testing_fqfn in _registry:
            existing_fqfn.append(testing_fqfn)

    return existing_fqfn
