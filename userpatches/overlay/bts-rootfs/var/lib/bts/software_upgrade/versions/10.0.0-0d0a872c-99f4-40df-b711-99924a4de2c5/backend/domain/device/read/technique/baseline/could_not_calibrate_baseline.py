from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from common.cqrs.effects import Event
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class CouldNotCalibrateBaseline(Event):
    integration_time: int
    led_intensity: int
    led_number: int
    possible_diagnose: str
    reading_id: ReadingId
    main_photodiode_last_value: Optional[int]
    reference_photodiode_last_value: Optional[int]
    occurred_at: Optional[datetime] = None

    def __str__(self):
        return f"Could not calibrate baseline. (led number: {self.led_number}, " \
               f"integration time: {self.integration_time}, led intensity: {self.led_intensity}, " \
               f"main ADU: {self.main_photodiode_last_value}, " \
               f"reference ADU: {self.reference_photodiode_last_value}), " \
               f"possible diagnose: {self.possible_diagnose}"
