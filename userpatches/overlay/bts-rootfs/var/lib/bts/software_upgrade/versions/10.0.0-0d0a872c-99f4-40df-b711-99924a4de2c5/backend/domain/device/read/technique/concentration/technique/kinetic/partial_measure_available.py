from dataclasses import field, dataclass
from typing import List

from common.cqrs.effects import Event
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, PartialMeasure
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class PartialMeasureAvailable(Event):
    reading_id: ReadingId
    technique_id: TechniqueId
    current_readings: List[PartialMeasure] = field(default_factory=lambda: [])
    issues: List[Issue] = field(default_factory=lambda: [])
