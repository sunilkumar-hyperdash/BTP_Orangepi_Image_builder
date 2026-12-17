from dataclasses import dataclass, field

from typing import Optional

from common.cqrs.effects import Command


@dataclass(frozen=True)
class CancelScheduledEvents(Command):
    key: Optional[str] = field(default=None)
