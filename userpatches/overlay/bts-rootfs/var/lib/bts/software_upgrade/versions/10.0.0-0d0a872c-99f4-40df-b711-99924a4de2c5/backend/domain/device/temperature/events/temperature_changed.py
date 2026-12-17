from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature


@dataclass(frozen=True)
class TemperatureChanged(Event):
    temperature: Temperature
    user_desired_temperature: Temperature
    system_target_temperature: Temperature
    peltier_mode: str
    peltier_period: int
