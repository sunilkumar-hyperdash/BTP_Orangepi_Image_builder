from typing import List

from common.serial.serial import Serial
from domain.device.status.device_issue import DeviceIssue, PhotometryBoardNotConnected


def gather_device_issues(serial: Serial) -> List[DeviceIssue]:
    issues = []
    if not serial.is_connected():
        issues += [PhotometryBoardNotConnected()]

    return issues
