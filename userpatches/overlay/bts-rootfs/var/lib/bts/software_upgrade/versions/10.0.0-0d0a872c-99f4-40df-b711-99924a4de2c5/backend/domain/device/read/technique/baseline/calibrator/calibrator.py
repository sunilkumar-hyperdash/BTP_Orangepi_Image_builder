import abc
from enum import Enum

from typing import Tuple, TypeVar

from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


class CalibrationMode(Enum):
    COARSE = 0
    FINE = 1
    UNSUPPORTED = 2     # added to test purpose


T = TypeVar('T')


class Calibrator(abc.ABC):
    @abc.abstractmethod
    def calibrate(self,
                  calibration_counts_target: int,
                  reading: MonoChromaticLightReading,
                  calibration_sequence: T,
                  calibration_mode: CalibrationMode,
                  iterations: int) \
            -> Tuple[bool, int, int, T, CalibrationMode, int]:
        pass
