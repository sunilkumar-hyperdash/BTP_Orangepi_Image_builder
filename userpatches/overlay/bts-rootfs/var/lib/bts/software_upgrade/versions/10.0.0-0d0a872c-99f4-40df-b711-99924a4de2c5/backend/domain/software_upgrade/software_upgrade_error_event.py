from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SoftwareUpgradeFailed(Event):
    version_id: str
    datetime: str
    error: str
