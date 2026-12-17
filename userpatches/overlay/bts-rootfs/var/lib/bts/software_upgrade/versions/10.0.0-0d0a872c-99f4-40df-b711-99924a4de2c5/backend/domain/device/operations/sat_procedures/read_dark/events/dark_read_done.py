from dataclasses import dataclass
from typing import List

from common.cqrs.effects import Event
from common.serialization.serializes_to_class_type import SerializesToClassType
from domain.reading.dark_reading import DarkReading


@dataclass
class DarkReadingResult(SerializesToClassType):
    integration_time: int
    number_of_readings: int
    main_photodiode_mean: float
    reference_photodiode_mean: float
    main_photodiode_std_dev: float
    reference_photodiode_std_dev: float


@dataclass
class DarkReadingLinearResult(SerializesToClassType):
    main_photodiode_slope: float
    main_photodiode_intercept: float
    reference_photodiode_slope: float
    reference_photodiode_intercept: float


@dataclass(frozen=True)
class DarkReadDone(Event):
    readings: List[DarkReading]
    readings_results: List[DarkReadingResult]
    readings_linear_result: DarkReadingLinearResult
    std_dev_maximum_limit: float
    intercept_minimum_limit: float
    intercept_maximum_limit: float
    slope_minimum_limit: float
    slope_maximum_limit: float
