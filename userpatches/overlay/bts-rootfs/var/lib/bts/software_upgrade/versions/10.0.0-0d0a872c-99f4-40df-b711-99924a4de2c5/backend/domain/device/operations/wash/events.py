from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class WashingDone(Event):
    pass


@dataclass(frozen=True)
class WashingStarted(Event):
    pass
