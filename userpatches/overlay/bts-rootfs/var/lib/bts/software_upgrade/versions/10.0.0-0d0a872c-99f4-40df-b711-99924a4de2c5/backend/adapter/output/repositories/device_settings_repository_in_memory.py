from domain.device.settings.device_settings import DeviceSettings
from domain.device.settings.settings_repository import DeviceSettingsRepository


class DeviceSettingsRepositoryInMemory(DeviceSettingsRepository):
    def __init__(self, initial_device_settings: DeviceSettings = DeviceSettings()):
        self.settings = initial_device_settings

    def save(self, state: DeviceSettings) -> None:
        self.settings = state

    def get(self) -> DeviceSettings:
        return self.settings
