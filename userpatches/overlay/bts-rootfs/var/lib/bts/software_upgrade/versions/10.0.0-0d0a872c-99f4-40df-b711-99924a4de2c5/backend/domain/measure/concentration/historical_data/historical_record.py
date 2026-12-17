from dataclasses import dataclass, field
from datetime import datetime
from typing import Union, Optional

from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured


@dataclass(frozen=True)
class HistoricalRecord:
    id: str
    reading_type: ReadingType
    technique_id: TechniqueId
    technique_name: str
    occurred_at: datetime
    measure: Union[ConcentrationSampleMeasured,
                   QualityControlMeasured,
                   ConcentrationCalibrationMeasured,
                   ConcentrationBlankMeasured,
                   AbsorbanceMeasured]
    technique_parameters: Union[TechniqueParameters, None]
    sample_id: Optional[SampleId] = field(default=None)
