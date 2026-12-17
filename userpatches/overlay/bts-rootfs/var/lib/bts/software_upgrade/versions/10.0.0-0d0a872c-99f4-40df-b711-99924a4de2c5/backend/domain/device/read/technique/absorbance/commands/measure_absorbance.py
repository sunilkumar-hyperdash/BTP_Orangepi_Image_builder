from dataclasses import dataclass, field
from typing import Union

from common.cqrs.effects import Command
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class MeasureAbsorbance(Command):
    reading_id: ReadingId
    parameters: AbsorbanceReadingParameters
    sample_id: Union[SampleId, None] = field(default=None)
