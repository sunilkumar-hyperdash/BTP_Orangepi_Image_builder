from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class CalibrateBaseline(Command):
    reading_id: ReadingId
    parameters: LedReadingParameters
