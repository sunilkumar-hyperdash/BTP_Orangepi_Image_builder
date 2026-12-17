import abc
from abc import abstractmethod

from common.cqrs.effects import Event


class Projection(abc.ABC):
    @abstractmethod
    def handle(self, event: Event):
        pass
