import abc
from abc import ABC

from domain.device.read.technique.concentration.technique.concentration_technique_saga import \
    ConcentrationTechniqueState


class ConcentrationTechniqueSagaRepository(ABC):
    @abc.abstractmethod
    def save(self, state: ConcentrationTechniqueState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> ConcentrationTechniqueState:
        pass
