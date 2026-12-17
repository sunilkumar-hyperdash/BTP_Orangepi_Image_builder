from dataclasses import dataclass
from typing import List, Union

from common.cqrs.effects import Event
from common.serialization.serializes_to_class_type import SerializesToClassType


@dataclass
class CalibrationResultSuccess(SerializesToClassType):
    led_number: int
    wavelength: int
    intensity: int
    integration_time: int
    main_photodiode_last_value: int
    reference_photodiode_last_value: int


@dataclass
class CalibrationResultFailed(SerializesToClassType):
    led_number: int
    wavelength: int
    error: str


CalibrationResult = Union[CalibrationResultSuccess, CalibrationResultFailed]


@dataclass(frozen=True)
class AllWavelengthsCalibrated(Event):
    lights_calibrated: List[CalibrationResult]
