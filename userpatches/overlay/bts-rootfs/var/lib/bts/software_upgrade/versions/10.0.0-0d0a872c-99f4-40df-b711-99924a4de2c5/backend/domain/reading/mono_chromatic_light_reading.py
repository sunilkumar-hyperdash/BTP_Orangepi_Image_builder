from dataclasses import dataclass
from datetime import datetime

from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading import Reading


@dataclass(frozen=True)
class MonoChromaticLightReading(Reading):
    photodiode_1: int
    photodiode_2: int
    parameters: LedReadingParameters
    occurred_at: datetime
