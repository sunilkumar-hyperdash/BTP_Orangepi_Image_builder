from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class PerformBiDarkReading(Command):
    main_integration_time: int
    reference_integration_time: int
    reading_id: ReadingId
