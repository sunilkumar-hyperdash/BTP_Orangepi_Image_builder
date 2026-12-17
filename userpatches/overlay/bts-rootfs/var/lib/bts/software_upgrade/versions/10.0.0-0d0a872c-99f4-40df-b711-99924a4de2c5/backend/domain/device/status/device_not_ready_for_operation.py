from dataclasses import dataclass
from typing import List

from common.cqrs.effects import Event
from domain.device.status.device_issue import DeviceIssue


@dataclass(frozen=True)
class DeviceNotReadyForOperation(Event):
    issues: List[DeviceIssue]
