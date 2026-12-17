from dataclasses import dataclass

from common.cqrs.effects import Query
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class GetAllTechniqueDefinitionsQuery(Query):
    pass


@dataclass(frozen=True)
class GetOneTechniqueDefinitionQuery(Query):
    technique_id: TechniqueId
