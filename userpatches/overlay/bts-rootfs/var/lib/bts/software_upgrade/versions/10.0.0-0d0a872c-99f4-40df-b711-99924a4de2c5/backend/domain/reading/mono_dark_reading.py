from dataclasses import dataclass

from domain.unit_types import Microsecond


@dataclass(frozen=True)
class MonoDarkReading:
    photodiode_1: int
    photodiode_2: int
    integration_time: Microsecond
