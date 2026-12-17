from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading


@dataclass(frozen=True)
class NewBichromaticLightReadingAvailable(Event):
    reading: BiChromaticLightReading
    type: ReadingType
