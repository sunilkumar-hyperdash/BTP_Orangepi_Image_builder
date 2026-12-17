from typing import List, Tuple

from domain.device.read.technique.baseline.calibrator.calibrator import CalibrationMode, Calibrator
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


class AlwaysCalibrated(Calibrator):
    def calibrate(self, calibration_counts_target, reading: MonoChromaticLightReading, calibration_sequence: List[int],
                  calibration_mode: CalibrationMode,
                  iterations: int) -> Tuple[bool, int, int, List[int], CalibrationMode, int]:
        return True, reading.parameters.integration_time, reading.parameters.intensity, [0], CalibrationMode.COARSE, 0
