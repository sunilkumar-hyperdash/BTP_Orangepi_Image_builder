from common.identity.uuidable_id import UuidableId
from domain.device.information.device_information import DeviceInformation
from domain.device.information.device_information_provider import \
    DeviceInformationProvider


class FakeDeviceInformationProvider(DeviceInformationProvider):
    def provide(self) -> DeviceInformation:
        device_information_as_dict = {
            "serial_code": "555",
            "device_tag": "production",
            "device_id": UuidableId("00000000-0000-0000-0000-000000000000"),
            "oem_id": "biosystems"
        }
        return DeviceInformation(**device_information_as_dict)
