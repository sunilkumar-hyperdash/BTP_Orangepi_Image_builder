from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class CurrentDateTimeUpdated(Event):
    year: int
    month: int
    day: int
    hour: int
    minutes: int
