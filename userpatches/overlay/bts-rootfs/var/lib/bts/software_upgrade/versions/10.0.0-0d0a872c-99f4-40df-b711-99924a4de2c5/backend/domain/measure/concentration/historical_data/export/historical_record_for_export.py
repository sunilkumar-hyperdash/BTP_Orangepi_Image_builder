from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List, Union

from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class ConcentrationMeasureForExport:
    id: ReadingId
    readingType: ReadingType
    result: Concentration
    absorbance: Absorbance
    valid: bool
    normal: bool


@dataclass(frozen=True)
class CalibrationMeasureReplicaForExport:
    id: ReadingId
    number: int
    concentration: Concentration
    absorbance: Absorbance


@dataclass(frozen=True)
class AbsorbanceReadingForExport:
    id: ReadingId
    readingType: ReadingType
    result: Absorbance
    valid: bool


@dataclass(frozen=True)
class ConcentrationSampleMeasuredForExport:
    absorbance: Absorbance
    concentration: Concentration
    normal: bool
    procedure_id: ProcedureId
    occurred_at: datetime
    replicas: List[ConcentrationMeasureForExport]
    sample_units: str
    technique_id: TechniqueId
    valid: bool


@dataclass(frozen=True)
class QualityControlMeasuredForExport:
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


@dataclass(frozen=True)
class ConcentrationCalibrationMeasuredForExport:
    absorbance: Absorbance
    calibration_point: int
    concentration: Concentration
    completed: bool
    occurred_at: datetime
    procedure_id: ProcedureId
    sample_units: str
    standard_factors: List[Factor]
    technique_id: TechniqueId
    valid: bool
    replicas: List[CalibrationMeasureReplicaForExport]


@dataclass(frozen=True)
class ConcentrationBlankMeasuredForExport:
    absorbance: Absorbance
    occurred_at: datetime
    procedure_id: ProcedureId
    replicas: List[AbsorbanceReadingForExport]
    valid: bool
    technique_id: TechniqueId


@dataclass(frozen=True)
class AbsorbanceMeasuredForExport:
    absorbance_value: Absorbance
    reading_id: ReadingId
    valid: bool
    occurred_at: datetime
    sample_id: Union[SampleId, None] = field(default=None)
    absorbance_reading_parameters: Union[AbsorbanceReadingParameters, None] = field(default=None)


@dataclass(frozen=True)
class HistoricalRecordForExport:
    id: str
    reading_type: ReadingType
    technique_id: TechniqueId
    technique_name: str
    occurred_at: datetime
    measure: Union[
        ConcentrationSampleMeasuredForExport,
        QualityControlMeasuredForExport,
        ConcentrationCalibrationMeasuredForExport,
        ConcentrationBlankMeasuredForExport,
        AbsorbanceMeasuredForExport]
    sample_id: Optional[SampleId]
