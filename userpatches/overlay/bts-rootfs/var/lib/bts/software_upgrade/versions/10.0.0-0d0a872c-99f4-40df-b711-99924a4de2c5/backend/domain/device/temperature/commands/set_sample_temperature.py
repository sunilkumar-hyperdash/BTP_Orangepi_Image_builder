from dataclasses import dataclass, field

from common.cqrs.effects import Command
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature


@dataclass(frozen=True)
class SetSampleTemperature(Command):
    temperature: Temperature
    ignore_thermal_adjustment: bool = field(default=False)
    temperature_stabilization_time: int = 0
