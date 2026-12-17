from dataclasses import dataclass
from typing import List

from domain.device.status.device_issue import DeviceIssue


@dataclass(frozen=True)
class DeviceStatus:
    ready: bool
    issues: List[DeviceIssue]
