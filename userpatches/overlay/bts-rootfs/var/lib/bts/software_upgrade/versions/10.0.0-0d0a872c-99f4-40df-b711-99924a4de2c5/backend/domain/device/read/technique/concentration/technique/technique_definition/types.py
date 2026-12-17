from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, List

from common.identity.uuidable_id import UuidableId
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.concentration import Concentration
from domain.measure.absorbance.absorbance import Absorbance

Seconds = int
Nanometers = int


class TechniqueId(UuidableId):
    pass


@dataclass(frozen=True)
class PartialMeasure:
    sequence: int
    absorbance: Absorbance
    occurred_at: str
    time: float
    period_absorbance: Optional[Absorbance] = field(default=None)
    period_concentration: Optional[Concentration] = field(default=None)
    issues: List[Issue] = field(default_factory=lambda: [])


class EnabledDisabledTypes(Enum):
    ENABLED = 'ENABLED'
    DISABLED = 'DISABLED'

    def serialize(self) -> str:
        return self.name


class CalibrationTypes(Enum):
    STANDARD = 'STANDARD'
    FACTOR = 'FACTOR'

    def serialize(self) -> str:
        return self.name


class MeasureTypes(Enum):
    END_POINT = 'END_POINT'
    FIXED_TIME = 'FIXED_TIME'
    DIFFERENTIAL = 'DIFFERENTIAL'
    KINETIC = 'KINETIC'

    def serialize(self) -> str:
        return self.name


@dataclass(frozen=True)
class CalibrationPoint:
    number: int
    concentration: Optional[Concentration] = field(default=Concentration(0))
    lot: Optional[str] = field(default=None)
    enabled: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)


@dataclass(frozen=True)
class CalibrationPointMeasure:
    number: int
    concentration: Concentration
    absorbance: Absorbance


@dataclass(frozen=True)
class QualityControlPoint:
    quality_control_level: int
    enabled: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    lot: Optional[str] = field(default=None)
    success_lower_limit: Optional[Concentration] = field(default=None)
    success_upper_limit: Optional[Concentration] = field(default=None)


class ReadingMode(Enum):
    MONOCHROMATIC = 'MONOCHROMATIC'
    BICHROMATIC = 'BICHROMATIC'

    def serialize(self) -> str:
        return self.name


class ReactionTypes(Enum):
    INCREASING = 'INCREASING'
    DECREASING = 'DECREASING'

    def serialize(self) -> str:
        return self.name
