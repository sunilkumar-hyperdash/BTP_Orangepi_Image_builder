import abc

from common.serialization.serializes_with_type import SerializesWithType


class Effect(abc.ABC, SerializesWithType):
    pass


class Event(Effect):
    pass


class Command(Effect):
    pass


class Query(Effect):
    pass
