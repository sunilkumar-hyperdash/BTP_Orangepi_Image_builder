from dataclasses import dataclass

from common.identity.uuidable_id import UuidableId


@dataclass(frozen=True)
class DeviceInformation:
    serial_code: str
    device_id: UuidableId
    device_tag: str
    oem_id: str
