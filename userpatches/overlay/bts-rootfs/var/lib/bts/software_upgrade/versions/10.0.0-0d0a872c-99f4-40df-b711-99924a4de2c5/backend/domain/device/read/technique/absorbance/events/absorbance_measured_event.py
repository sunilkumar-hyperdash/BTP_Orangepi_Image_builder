from dataclasses import dataclass, field
from datetime import datetime
from typing import Union

from common.cqrs.effects import Event
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class AbsorbanceMeasured(Event):
    absorbance_value: Absorbance
    reading_id: ReadingId
    valid: bool
    occurred_at: datetime
    parameters: Union[LedReadingParameters, BiChromaticReadingParameters]
    absorbance_reading_parameters: Union[AbsorbanceReadingParameters, None] = field(default=None)
    sample_id: Union[SampleId, None] = field(default=None)
