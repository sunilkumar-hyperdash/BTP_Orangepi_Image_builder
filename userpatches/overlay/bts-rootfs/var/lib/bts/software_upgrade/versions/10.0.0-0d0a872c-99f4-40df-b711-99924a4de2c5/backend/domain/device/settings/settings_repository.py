import abc

from domain.device.settings.device_settings import DeviceSettings


class DeviceSettingsRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: DeviceSettings) -> None:
        pass

    @abc.abstractmethod
    def get(self) -> DeviceSettings:
        pass
