from dataclasses import dataclass

from common.cqrs.effects import Command


@dataclass(frozen=True)
class SetDateTime(Command):
    year: int
    month: int
    day: int
    hour: int
    minutes: int
    time_zone: str
