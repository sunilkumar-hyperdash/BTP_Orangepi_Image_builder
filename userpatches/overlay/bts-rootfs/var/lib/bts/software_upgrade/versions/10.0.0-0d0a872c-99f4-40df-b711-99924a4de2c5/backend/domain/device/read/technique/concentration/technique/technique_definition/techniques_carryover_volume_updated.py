from dataclasses import dataclass
from typing import List

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


@dataclass(frozen=True)
class TechniquesCarryoverVolumeUpdated(Event):
    techniques_definition: List[TechniqueDefinition]