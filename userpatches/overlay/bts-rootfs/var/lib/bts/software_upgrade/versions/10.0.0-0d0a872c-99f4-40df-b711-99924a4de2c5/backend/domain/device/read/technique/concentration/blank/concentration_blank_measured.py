from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from common.cqrs.effects import Event
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.entities.absorbance_reading import AbsorbanceReading
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.dark_reading import DarkReading
from domain.reading.light_reading import LightReading


@dataclass(frozen=True)
class ConcentrationBlankMeasured(Event):
    absorbance: Absorbance
    occurred_at: datetime
    procedure_id: ProcedureId
    replicas: List[AbsorbanceReading]
    valid: bool
    technique_id: TechniqueId
    baseline_reading: LightReading
    dark_reading: DarkReading
    operator_id: Optional[OperatorId] = field(default=None)
    issues: List[Issue] = field(default_factory=lambda: [])
