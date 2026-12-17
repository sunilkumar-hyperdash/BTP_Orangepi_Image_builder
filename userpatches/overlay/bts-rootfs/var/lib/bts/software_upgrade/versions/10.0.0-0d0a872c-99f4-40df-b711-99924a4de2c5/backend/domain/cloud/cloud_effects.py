from typing import Generic, TypeVar

from common.cqrs.effects import Command


class CloudCommand(Command):
    pass


ResponseType = TypeVar("ResponseType")


class CloudQuery(Command, Generic[ResponseType]):
    pass
