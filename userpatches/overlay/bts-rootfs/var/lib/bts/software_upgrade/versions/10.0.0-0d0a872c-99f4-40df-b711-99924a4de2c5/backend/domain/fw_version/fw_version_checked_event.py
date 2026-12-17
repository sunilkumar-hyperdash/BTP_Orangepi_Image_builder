from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class FirmwareVersionChecked(Event):
    has_to_update: bool
