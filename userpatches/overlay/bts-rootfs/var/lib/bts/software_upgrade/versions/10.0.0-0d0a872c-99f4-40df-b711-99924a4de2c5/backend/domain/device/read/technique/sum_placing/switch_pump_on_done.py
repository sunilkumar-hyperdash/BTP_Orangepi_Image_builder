from dataclasses import dataclass, field

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SwitchPumpOnDone(Event):
    status: str = field(default='')
