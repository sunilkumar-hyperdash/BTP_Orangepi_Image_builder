from domain.device.status.device_status import DeviceStatus
from domain.device.status.device_status_repository import DeviceStatusRepository


class DeviceStatusRepositoryInMemory(DeviceStatusRepository):
    def __init__(self, initial_device_status: DeviceStatus = DeviceStatus(ready=False, issues=[])):
        self.status = initial_device_status

    def save(self, state: DeviceStatus) -> None:
        self.status = state

    def get(self) -> DeviceStatus:
        return self.status
