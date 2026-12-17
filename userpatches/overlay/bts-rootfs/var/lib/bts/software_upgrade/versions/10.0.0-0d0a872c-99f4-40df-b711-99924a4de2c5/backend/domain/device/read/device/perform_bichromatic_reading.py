from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class PerformBichromaticReading(Command):
    main: LedReadingParameters
    reference: LedReadingParameters
    type: ReadingType
    reading_id: ReadingId
