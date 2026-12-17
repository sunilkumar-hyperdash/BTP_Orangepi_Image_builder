import abc

from domain.device.operations.sat_procedures.read_dark.read_dark_saga import ReadDarkState


class ReadDarkProcessStateRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: ReadDarkState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> ReadDarkState:
        pass
