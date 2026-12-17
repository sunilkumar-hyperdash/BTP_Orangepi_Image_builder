import abc
from typing import Optional

from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters


class TechniqueParametersRepository(abc.ABC):
    @abc.abstractmethod
    def search_by_id(self, technique_id: TechniqueId) -> Optional[TechniqueParameters]:
        pass

    @abc.abstractmethod
    def save(self, technique: TechniqueParameters) -> None:
        pass
