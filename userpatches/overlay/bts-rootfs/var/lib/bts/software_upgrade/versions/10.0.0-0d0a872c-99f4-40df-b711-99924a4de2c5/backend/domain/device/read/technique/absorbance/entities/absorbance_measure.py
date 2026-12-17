from dataclasses import dataclass

from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class AbsorbanceMeasure:
    id: ReadingId
    result: Absorbance
    parameters: AbsorbanceReadingParameters
