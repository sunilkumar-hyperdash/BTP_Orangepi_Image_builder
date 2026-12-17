import json

from dacite import from_dict

from common.identity.uuidable_id import UuidableId
from domain.device.information.device_information import DeviceInformation
from domain.device.information.device_information_provider import DeviceInformationProvider


class FilesystemDeviceInformationProvider(DeviceInformationProvider):
    def __init__(self, bts_state_path: str):
        self.bts_state_path = bts_state_path

    def provide(self) -> DeviceInformation:
        with open(f'{self.bts_state_path}/device_information.json', 'r') as device_information_file:
            device_information_as_dict = json.load(device_information_file)
            return from_dict(DeviceInformation, {
                **device_information_as_dict,
                "device_id": UuidableId(device_information_as_dict["device_id"])
            })
