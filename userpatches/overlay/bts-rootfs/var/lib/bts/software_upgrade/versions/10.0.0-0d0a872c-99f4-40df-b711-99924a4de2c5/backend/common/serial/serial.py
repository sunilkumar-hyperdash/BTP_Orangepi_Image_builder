import abc


class Serial(abc.ABC):
    @abc.abstractmethod
    def recv(self) -> str:
        pass

    @abc.abstractmethod
    def send(self, msgs):
        pass

    @abc.abstractmethod
    def is_connected(self) -> bool:
        pass

