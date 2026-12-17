from dataclasses import dataclass

from domain.unit_types import Microsecond


@dataclass
class LedReadingParameters:
    led_number: int
    intensity: int
    integration_time: Microsecond
