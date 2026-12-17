from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class IncubationTimeExpired(Event):
    reading_id: ReadingId
