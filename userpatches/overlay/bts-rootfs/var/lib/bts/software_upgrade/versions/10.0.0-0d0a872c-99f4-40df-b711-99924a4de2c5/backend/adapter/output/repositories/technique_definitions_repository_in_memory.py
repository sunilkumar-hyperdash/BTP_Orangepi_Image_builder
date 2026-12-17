from typing import List

from adapter.output.logging.logger import get_logger
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import UnknownTechnique
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId

logger = get_logger(__name__)


class TechniqueDefinitionsRepositoryInMemory(TechniqueDefinitionsRepository):

    def __init__(self, initial_techniques: List[TechniqueDefinition] = None):
        self.techniques = {}
        if initial_techniques is not None:
            [self.save(technique) for technique in initial_techniques]

    def exists(self, technique_id: TechniqueId) -> bool:
        return technique_id.contents.__str__() in self.techniques

    def by_id(self, technique_id: TechniqueId) -> TechniqueDefinition:
        technique_data = self.techniques.get(technique_id.contents.__str__())
        if technique_data is None:
            raise UnknownTechnique(
                'Could not find technique_definition by id {}'.format(technique_id.contents.__str__()))
        return technique_data

    def all(self) -> List[TechniqueDefinition]:
        return [technique for (key, technique) in self.techniques.items()]

    def save(self, technique: TechniqueDefinition) -> None:
        self.techniques[technique.id.contents.__str__()] = technique
