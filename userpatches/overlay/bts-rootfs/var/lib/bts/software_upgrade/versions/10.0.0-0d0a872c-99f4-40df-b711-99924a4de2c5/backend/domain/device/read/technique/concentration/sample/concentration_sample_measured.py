from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from common.cqrs.effects import Event
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.concentration_measure import ConcentrationMeasure
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.dark_reading import DarkReading
from domain.reading.light_reading import LightReading


@dataclass(frozen=True)
class ConcentrationSampleMeasured(Event):
    absorbance: Absorbance
    concentration: Concentration
    normal: bool
    procedure_id: ProcedureId
    occurred_at: datetime
    replicas: List[ConcentrationMeasure]
    sample_units: str
    technique_id: TechniqueId
    valid: bool
    baseline_reading: LightReading
    dark_reading: DarkReading
    sample_id: Optional[SampleId] = field(default=None)
    operator_id: Optional[OperatorId] = field(default=None)
    blank: Optional[Absorbance] = field(default=None)
    issues: List[Issue] = field(default_factory=lambda: [])
