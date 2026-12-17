import datetime
from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class TechniqueDefinitionDeleted(Event):
    technique_id: TechniqueId
    deleted_at: datetime
