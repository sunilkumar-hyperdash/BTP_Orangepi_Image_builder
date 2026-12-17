import abc

from domain.device.status.device_status import DeviceStatus


class DeviceStatusRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: DeviceStatus) -> None:
        pass

    @abc.abstractmethod
    def get(self) -> DeviceStatus:
        pass
