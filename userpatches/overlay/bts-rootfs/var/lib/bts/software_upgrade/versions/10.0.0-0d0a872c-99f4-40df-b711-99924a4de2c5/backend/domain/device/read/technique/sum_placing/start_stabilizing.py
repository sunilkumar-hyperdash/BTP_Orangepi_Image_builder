from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_definition.types import Seconds
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class StartStabilizing(Event):
    reading_id: ReadingId
    duration: Seconds
