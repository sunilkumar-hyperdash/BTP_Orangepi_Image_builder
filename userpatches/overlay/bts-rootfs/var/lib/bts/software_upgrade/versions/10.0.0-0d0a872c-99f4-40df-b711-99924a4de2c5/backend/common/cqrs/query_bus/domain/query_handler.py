import abc
from abc import abstractmethod


class QueryHandler(abc.ABC):
    @abstractmethod
    def execute(self, query):
        pass
