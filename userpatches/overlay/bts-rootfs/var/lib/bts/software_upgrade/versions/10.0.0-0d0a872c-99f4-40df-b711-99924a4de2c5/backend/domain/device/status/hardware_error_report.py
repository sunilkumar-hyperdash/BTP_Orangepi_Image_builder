from dataclasses import dataclass

from adapter.internal.device.client.serial_responses import FAIL_VALUE
from common.cqrs.effects import Event

@dataclass(frozen=True)
class HardwareErrorReport(Event):
    temp_status: str
    peltier_fan_status: str

    def is_peltier_and_peltier_fan_error(self) -> bool:
        return self.temp_status == FAIL_VALUE and self.peltier_fan_status == FAIL_VALUE

    def is_heater_error(self) -> bool:
        return self.temp_status == FAIL_VALUE and self.peltier_fan_status != FAIL_VALUE

    def is_peltier_fan_error(self) -> bool:
        return self.temp_status != FAIL_VALUE and self.peltier_fan_status == FAIL_VALUE