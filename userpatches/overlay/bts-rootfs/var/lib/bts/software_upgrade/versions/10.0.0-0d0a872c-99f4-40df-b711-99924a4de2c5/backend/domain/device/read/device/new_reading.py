from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class NewReading(Event):
    status: str
    photodiode_1: int
    photodiode_2: int
