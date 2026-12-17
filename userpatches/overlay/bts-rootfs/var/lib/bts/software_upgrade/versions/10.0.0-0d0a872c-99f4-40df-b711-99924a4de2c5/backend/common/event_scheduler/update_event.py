from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class UpdateEvent(Event):
    order: int
    total: int

