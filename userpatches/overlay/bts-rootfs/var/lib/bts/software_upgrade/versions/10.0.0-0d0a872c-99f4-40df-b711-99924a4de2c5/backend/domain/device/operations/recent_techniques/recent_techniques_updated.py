from dataclasses import dataclass
from typing import List

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class RecentTechniquesUpdated(Event):
    recent_techniques: List[TechniqueId]
