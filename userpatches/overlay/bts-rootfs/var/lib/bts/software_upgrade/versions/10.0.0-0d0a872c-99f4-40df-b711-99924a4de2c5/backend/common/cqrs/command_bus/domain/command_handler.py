import abc
from abc import abstractmethod


class CommandHandler(abc.ABC):
    @abstractmethod
    def execute(self, command):
        pass
