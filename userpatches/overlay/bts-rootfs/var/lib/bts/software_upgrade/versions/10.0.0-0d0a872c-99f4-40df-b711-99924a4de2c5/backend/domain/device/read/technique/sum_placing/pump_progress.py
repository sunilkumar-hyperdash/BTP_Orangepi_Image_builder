from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class PumpProgress(Event):
    pending_steps: int
    total_steps: int
