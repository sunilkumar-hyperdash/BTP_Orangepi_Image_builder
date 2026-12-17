from dataclasses import dataclass

from common.cqrs.effects import Event


@dataclass(frozen=True)
class SendCloudDeviceStatusSent(Event):
    message: str
    body: dict
