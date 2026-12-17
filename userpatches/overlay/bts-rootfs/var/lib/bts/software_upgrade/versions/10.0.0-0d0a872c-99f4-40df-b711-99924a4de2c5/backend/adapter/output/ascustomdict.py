import copy
from dataclasses import _is_dataclass_instance, fields
from datetime import datetime
from enum import Enum
from types import FunctionType

from common.serialization.serializes_with_type import SerializesWithType


def _is_serializable(obj):
    """Returns True if obj is an instance or sub-instance of ID class"""
    return any((an_ancestor for an_ancestor in obj.__class__.__mro__ if getattr(an_ancestor, 'serialize', False)))


def ascustomdict(obj, *, dict_factory=dict):
    if not _is_dataclass_instance(obj) and not isinstance(obj, (list, dict)):
        raise TypeError("ascustomdict() should be called on dataclass instances")
    return _asdict_inner(obj, dict_factory)


def _asdict_inner(obj, dict_factory):
    if _is_serializable(obj):
        return obj.serialize()
    elif isinstance(obj, Enum):
        return obj.value
    elif isinstance(obj, datetime):
        return obj.replace(microsecond=0).isoformat()
    elif _is_dataclass_instance(obj):
        result = []
        for f in fields(obj):
            value = _asdict_inner(getattr(obj, f.name), dict_factory)
            result.append((f.name, value))
        if issubclass(obj.__class__, SerializesWithType):
            result.append(('type', obj.__class__.__name__))
        return dict_factory(result)
    elif isinstance(obj, tuple) and hasattr(obj, '_fields'):
        # obj is a namedtuple.  Recurse into it, but the returned
        # object is another namedtuple of the same type.  This is
        # similar to how other list- or tuple-derived classes are
        # treated (see below), but we just need to create them
        # differently because a namedtuple's __init__ needs to be
        # called differently (see bpo-34363).

        # I'm not using namedtuple's _asdict()
        # method, because:
        # - it does not recurse in to the namedtuple fields and
        #   convert them to dicts (using dict_factory).
        # - I don't actually want to return a dict here.  The the main
        #   use case here is json.dumps, and it handles converting
        #   namedtuples to lists.  Admittedly we're losing some
        #   information here when we produce a json list instead of a
        #   dict.  Note that if we returned dicts here instead of
        #   namedtuples, we could no longer call asdict() on a data
        #   structure where a namedtuple was used as a dict key.

        return type(obj)(*[_asdict_inner(v, dict_factory) for v in obj])
    elif isinstance(obj, (list, tuple)):
        # Assume we can create an object of this type by passing in a
        # generator (which is not true for namedtuples, handled
        # above).
        return type(obj)(_asdict_inner(v, dict_factory) for v in obj)
    elif isinstance(obj, set):
        # Assume we can create an object of this type by passing in a
        # generator (which is not true for namedtuples, handled
        # above).
        return list(_asdict_inner(v, dict_factory) for v in obj)
    elif isinstance(obj, dict):
        return type(obj)((_asdict_inner(k, dict_factory),
                          _asdict_inner(v, dict_factory))
                         for k, v in obj.items())
    elif isinstance(obj, FunctionType) or callable(obj):
        return f'"Callable {obj.__name__}"'
    elif is_builtins_instance(obj):
        return copy.deepcopy(obj)
    else:
        return f'Non serializable instance of "{obj.__class__.__name__}"'


def is_builtins_instance(obj):
    return obj.__class__.__module__ == 'builtins'
