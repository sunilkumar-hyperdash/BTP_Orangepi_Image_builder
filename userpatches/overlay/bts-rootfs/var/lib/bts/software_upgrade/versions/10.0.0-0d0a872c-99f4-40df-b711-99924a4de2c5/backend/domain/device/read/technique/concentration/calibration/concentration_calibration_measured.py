from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from common.cqrs.effects import Event
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.calibration.calibration_error import CalibrationError
from domain.device.read.technique.concentration.calibration.calibration_point_measure_replica import \
    CalibrationPointMeasureReplica
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, \
    CalibrationPointMeasure
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.dark_reading import DarkReading
from domain.reading.light_reading import LightReading


@dataclass(frozen=True)
class ConcentrationCalibrationMeasured(Event):
    absorbance: Absorbance
    baseline_reading: LightReading
    calibration_point: int
    concentration: Concentration
    completed: bool
    dark_reading: DarkReading
    occurred_at: datetime
    procedure_id: ProcedureId
    replicas: List[CalibrationPointMeasureReplica]
    sample_units: str
    standard_calibration_set: List[CalibrationPointMeasure]
    standard_factors: List[Factor]
    technique_id: TechniqueId
    valid: bool
    calibration_errors: List[CalibrationError] = field(default_factory=lambda: [])
    operator_id: Optional[OperatorId] = field(default=None)
    issues: List[Issue] = field(default_factory=lambda: [])
