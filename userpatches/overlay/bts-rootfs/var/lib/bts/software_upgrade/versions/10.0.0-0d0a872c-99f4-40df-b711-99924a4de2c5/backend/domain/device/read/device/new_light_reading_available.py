from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class NewLightReadingAvailable(Event):
    reading: MonoChromaticLightReading
    type: ReadingType
    reading_id: ReadingId
