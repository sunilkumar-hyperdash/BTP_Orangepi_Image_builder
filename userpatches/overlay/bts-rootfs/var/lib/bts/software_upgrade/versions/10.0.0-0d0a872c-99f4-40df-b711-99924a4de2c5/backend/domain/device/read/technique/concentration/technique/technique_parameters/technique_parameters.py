from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List

from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, \
    CalibrationPointMeasure
from domain.device.read.technique.concentration.calibration.calibration_error import CalibrationError
from domain.measure.absorbance.absorbance import Absorbance


@dataclass(frozen=True)
class TechniqueParameters:
    technique_id: TechniqueId
    reagent_blank_absorbance: Optional[Absorbance] = field(default=None)
    reagent_blank_date: Optional[datetime] = field(default=None)
    factor: Optional[Factor] = field(default=None)
    factor_date: Optional[datetime] = field(default=None)
    calibration_errors: List[CalibrationError] = field(default_factory=lambda: [])
    standard_date: Optional[datetime] = field(default=None)
    standard_calibration: List[CalibrationPointMeasure] = field(default_factory=lambda: [])
    standard_factors: List[Factor] = field(default_factory=lambda: [])
    needs_calibration: bool = field(default=True)
