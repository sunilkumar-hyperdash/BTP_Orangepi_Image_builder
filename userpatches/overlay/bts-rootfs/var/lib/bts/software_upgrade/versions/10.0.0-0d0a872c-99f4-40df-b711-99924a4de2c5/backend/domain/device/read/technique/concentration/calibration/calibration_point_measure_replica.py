from dataclasses import dataclass, field
from typing import List

from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.kinetic.partial_measure_available import PartialMeasure
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class CalibrationPointMeasureReplica:
    id: ReadingId
    number: int
    concentration: Concentration
    absorbance: Absorbance
    readings: List[PartialMeasure] = field(default_factory=lambda: [])
    issues: List[Issue] = field(default_factory=lambda: [])
