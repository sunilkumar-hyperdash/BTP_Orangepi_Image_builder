from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from common.cqrs.effects import Event
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.kinetic.partial_measure_available import PartialMeasure
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.dark_reading import DarkReading
from domain.reading.light_reading import LightReading


@dataclass(frozen=True)
class QualityControlMeasured(Event):
    concentration: Concentration
    sigma: float
    absorbance: Absorbance
    compliant: bool
    occurred_at: datetime
    procedure_id: ProcedureId
    quality_control_level: int
    sample_units: str
    success_lower_limit: Concentration
    success_upper_limit: Concentration
    success_average: Concentration
    technique_id: TechniqueId
    baseline_reading: LightReading
    dark_reading: DarkReading
    quality_control_lot: Optional[str] = field(default=None)
    readings: List[PartialMeasure] = field(default_factory=lambda: [])
    operator_id: Optional[OperatorId] = field(default=None)
    issues: List[Issue] = field(default_factory=lambda: [])
