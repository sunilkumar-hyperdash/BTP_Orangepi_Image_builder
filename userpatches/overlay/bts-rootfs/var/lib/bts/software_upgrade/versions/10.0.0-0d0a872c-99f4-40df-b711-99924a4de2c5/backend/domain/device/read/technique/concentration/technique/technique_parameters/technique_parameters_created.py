from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


@dataclass(frozen=True)
class TechniqueParametersCreated(Event):
    technique_definition: TechniqueDefinition
    updated_at: datetime
    changed_properties: List[str] = field(default_factory=lambda: [])
