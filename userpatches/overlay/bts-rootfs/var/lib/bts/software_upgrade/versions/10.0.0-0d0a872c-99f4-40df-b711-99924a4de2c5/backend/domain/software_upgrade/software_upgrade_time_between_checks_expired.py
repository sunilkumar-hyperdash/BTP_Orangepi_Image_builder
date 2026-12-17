from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SoftwareUpgradeTimeBetweenChecksExpired(Event):
    pass
