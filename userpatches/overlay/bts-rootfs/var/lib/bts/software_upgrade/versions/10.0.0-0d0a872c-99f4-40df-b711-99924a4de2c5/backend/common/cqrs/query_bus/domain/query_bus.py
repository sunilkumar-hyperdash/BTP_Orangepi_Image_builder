import abc
from typing import TypeVar

from common.cqrs.effects import Query

T = TypeVar("T")


class QueryBus(abc.ABC):
    @abc.abstractmethod
    def handle(self, query: Query) -> T:
        pass

    @abc.abstractmethod
    def register(self, query_type: TypeVar, callback_type: TypeVar) -> None:
        pass
