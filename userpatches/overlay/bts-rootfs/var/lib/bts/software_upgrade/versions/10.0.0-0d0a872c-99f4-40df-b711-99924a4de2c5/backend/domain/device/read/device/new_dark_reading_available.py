from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.reading.dark_reading import DarkReading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class NewDarkReadingAvailable(Event):
    reading: DarkReading
    reading_id: ReadingId
