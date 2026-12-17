import abc

from domain.device.read.technique.absorbance.measure_absorbance_saga import MeasureAbsorbanceSagaState


class MeasureAbsorbanceSagaRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: MeasureAbsorbanceSagaState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> MeasureAbsorbanceSagaState:
        pass
