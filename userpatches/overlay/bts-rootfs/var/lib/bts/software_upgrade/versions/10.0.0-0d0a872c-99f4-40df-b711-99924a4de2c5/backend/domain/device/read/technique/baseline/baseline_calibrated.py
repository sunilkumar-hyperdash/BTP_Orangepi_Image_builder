from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.reading.led_reading_parameters import LedReadingParameters


@dataclass(frozen=True)
class BaselineCalibrated(Event):
    parameters: LedReadingParameters
    main_photodiode_last_value: int
    reference_photodiode_last_value: int
