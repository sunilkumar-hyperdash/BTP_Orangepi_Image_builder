from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class CancelCalibrateAllWavelengths(Command):
    pass
