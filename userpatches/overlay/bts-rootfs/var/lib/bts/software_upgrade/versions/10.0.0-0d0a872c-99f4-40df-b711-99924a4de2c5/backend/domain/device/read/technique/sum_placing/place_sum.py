from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.cuvette_type import CuvetteType
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class PlaceSum(Command):
    reading_id: ReadingId
    sample_volume: int
    temperature: Temperature
    stabilization_time: int
    incubation_time: int
    cuvette_type: CuvetteType
    carryover_movement: bool
    forward_steps_correction: int
    backward_steps_correction: int
