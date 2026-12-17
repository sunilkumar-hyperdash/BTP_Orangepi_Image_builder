from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class AbsorbanceMeasureStarted(Event):
    pass
