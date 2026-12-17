from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class MeasureAbsorbanceBaseline(Command):
    reading_id: ReadingId
    parameters: AbsorbanceReadingParameters
