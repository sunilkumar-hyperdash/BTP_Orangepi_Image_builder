import functools
import re
from datetime import datetime, date
from enum import Enum
from typing import List, Callable, Dict, Any, Type, TypeVar, Union

from dacite import Config, from_dict
from flask.json import JSONEncoder, jsonify
from injector import Injector

from apps.api.app.api_type_hooks import TypeHooks
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.query_bus.domain.query_bus import QueryBus

T = TypeVar("T")
FromUntypedDict = Callable[[Type[T], Dict[str, Any]], T]


def register_command_handlers(injector: Injector, command_bus: CommandBus, event_bus: EventBus,
                              modules: List[Callable]):
    for module in modules:
        module(injector, command_bus, event_bus)


def register_event_handlers(injector: Injector, event_bus: EventBus, modules: List[Callable]) -> None:
    for module in modules:
        module(injector, event_bus)


def register_query_handlers(injector: Injector, query_bus: QueryBus, modules: List[Callable]):
    for module in modules:
        module(injector, query_bus)


def to_message_response(message: str):
    return {'message': message}


def return_json(view):
    @functools.wraps(view)
    def wrapped_view(**values):
        response, status = view(**values)
        return jsonify(response), status

    return wrapped_view


def from_untyped_dict(type_hooks: Dict, data_class: Type[T], data: Dict[str, Any]) -> T:
    return from_dict(data_class, data,
                     config=Config(
                         type_hooks=type_hooks))


def camel_to_underscore(name):
    camel_pat = re.compile(r'([A-Z])')
    return camel_pat.sub(lambda x: '_' + x.group(1).lower(), name)


def underscore_to_lower_camel(name):
    under_pat = re.compile(r'_([a-z])')
    return under_pat.sub(lambda x: x.group(1).upper(), name)


def underscore_to_upper_camel(name):
    lower_camel = underscore_to_lower_camel(name)
    return lower_camel[:1].upper() + lower_camel[1:]


def convert_array(array: List, convert_function: Callable) -> List:
    new_array = []
    for item in array:
        if isinstance(item, list):
            new_array.append(convert_array(item, convert_function))
        elif isinstance(item, dict):
            new_array.append(convert_dict_keys(item, convert_function))
        else:
            new_array.append(item)

    return new_array


def convert_dict_keys(dictionary: Dict, convert_function: Callable) -> Dict:
    new_dictionary = {}
    for k, v in dictionary.items():
        if isinstance(v, dict):
            new_dictionary[convert_function(k)] = convert_dict_keys(v, convert_function)
        elif isinstance(v, list):
            new_dictionary[convert_function(k)] = convert_array(v, convert_function)
        else:
            new_dictionary[convert_function(k)] = v

    return new_dictionary


def from_javascript(input: Union[Dict, List]) -> Union[Dict, List]:
    if isinstance(input, list):
        return list(map(lambda x: convert_dict_keys(x, camel_to_underscore), input))
    else:
        return convert_dict_keys(input, camel_to_underscore)


def to_javascript(dictionary: Dict) -> Dict:
    return convert_dict_keys(dictionary, underscore_to_lower_camel)


# fixme: killme once UI is converted to proper event names
def firmware_events_to_ui(dictionary: Dict) -> Dict:
    result = convert_dict_keys(dictionary, underscore_to_lower_camel)
    result['type'] = result['type'].upper()
    return result


def hydrate_object(type_hooks: TypeHooks, object_type: Type[T],
                   data: Dict) -> T:
    return from_dict(object_type, data, config=Config(type_hooks=type_hooks))


class CustomJSONEncoder(JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.name
        elif isinstance(obj, (datetime, date)):
            return obj.isoformat()
        try:
            iterable = iter(obj)
        except TypeError:
            pass
        else:
            return list(iterable)
        return JSONEncoder.default(self, obj)
