from dataclasses import dataclass, field
from typing import Optional, Type

from common.cqrs.effects import Command, Event


@dataclass(frozen=True)
class ScheduleEvent(Command):
    event: Event
    seconds_later: int
    key: str
    update_event_type: Optional[Type] = field(default=None)
    update_every: Optional[int] = field(default=None)
