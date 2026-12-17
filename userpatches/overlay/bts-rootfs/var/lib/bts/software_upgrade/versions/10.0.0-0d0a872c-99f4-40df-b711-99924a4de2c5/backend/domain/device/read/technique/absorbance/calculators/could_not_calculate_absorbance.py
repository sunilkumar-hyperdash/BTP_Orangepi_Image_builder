from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class CouldNotCalculateAbsorbance(Event):
    integration_time: int
    led_intensity: int
    led_number: int
    reading_id: ReadingId
    possible_diagnose: str
    main_photodiode_value: int
    reference_photodiode_value: int
