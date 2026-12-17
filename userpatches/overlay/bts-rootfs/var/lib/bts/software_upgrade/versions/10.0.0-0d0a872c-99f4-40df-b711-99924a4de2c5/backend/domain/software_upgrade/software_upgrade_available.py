from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SoftwareUpgradeAvailable(Event):
    version_id: str
