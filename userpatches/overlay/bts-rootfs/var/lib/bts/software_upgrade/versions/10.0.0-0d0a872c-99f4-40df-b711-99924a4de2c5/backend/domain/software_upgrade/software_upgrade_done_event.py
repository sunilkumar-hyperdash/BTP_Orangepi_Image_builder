from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SoftwareUpgradeDone(Event):
    version_id: str
    datetime: str
