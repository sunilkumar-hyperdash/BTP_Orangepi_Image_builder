from abc import abstractmethod, ABC

from domain.device.read.technique.sum_placing.bts_place_sum_saga import PlaceSumSagaState


class PlaceSumSagaRepository(ABC):
    @abstractmethod
    def save(self, state: PlaceSumSagaState) -> None:
        pass

    @abstractmethod
    def state(self) -> PlaceSumSagaState:
        pass
