from dataclasses import fields
from typing import TypeVar, Type

T = TypeVar("T")


def evolve(what: object, into: Type[T], **successor_properties) -> T:
    target_properties = fields(into)
    target_properties_names = list(map(lambda f: f.name, target_properties))
    relevant_properties_from_ancestor = {k: v for k, v in what.__dict__.items() if k in target_properties_names}
    return into(**dict(relevant_properties_from_ancestor, **successor_properties))
