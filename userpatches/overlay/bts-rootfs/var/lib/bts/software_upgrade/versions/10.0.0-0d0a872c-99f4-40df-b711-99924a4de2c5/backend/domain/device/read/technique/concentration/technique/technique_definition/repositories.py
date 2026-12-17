import abc
from typing import List

from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


class TechniqueDefinitionsRepository(abc.ABC):
    @abc.abstractmethod
    def by_id(self, technique_id: TechniqueId) -> TechniqueDefinition:
        pass

    @abc.abstractmethod
    def all(self) -> List[TechniqueDefinition]:
        pass

    @abc.abstractmethod
    def exists(self, technique_id: TechniqueId) -> bool:
        pass

    @abc.abstractmethod
    def save(self, technique: TechniqueDefinition) -> None:
        pass
