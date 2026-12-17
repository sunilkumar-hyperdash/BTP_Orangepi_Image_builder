from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.settings.device_settings import DeviceSettings


@dataclass(frozen=True)
class DeviceSettingsUpdated(Event):
    device_settings:  DeviceSettings