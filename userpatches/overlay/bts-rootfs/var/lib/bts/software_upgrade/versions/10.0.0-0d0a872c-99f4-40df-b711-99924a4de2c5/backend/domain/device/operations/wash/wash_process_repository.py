import abc

from domain.device.operations.wash.wash_process import WashProcessState


class WashProcessStateRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: WashProcessState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> WashProcessState:
        pass
