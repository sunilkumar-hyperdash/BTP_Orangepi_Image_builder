import datetime
from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


@dataclass(frozen=True)
class TechniqueDefinitionCreated(Event):
    technique_definition: TechniqueDefinition
    created_at: datetime
