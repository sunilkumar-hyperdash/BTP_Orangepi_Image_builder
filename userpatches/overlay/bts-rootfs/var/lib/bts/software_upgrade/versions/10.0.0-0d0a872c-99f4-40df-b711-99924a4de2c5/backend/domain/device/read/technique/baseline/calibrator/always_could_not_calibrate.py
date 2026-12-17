from typing import List, Tuple

from domain.device.read.technique.baseline.calibrator.calibrate_to_980k import CouldNotCalibrateError
from domain.device.read.technique.baseline.calibrator.calibrator import CalibrationMode, Calibrator
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


class AlwaysCouldNotCalibrate(Calibrator):
    def calibrate(self, calibration_counts_target, reading: MonoChromaticLightReading, calibration_sequence: List[int],
                  calibration_mode: CalibrationMode,
                  iterations: int) -> Tuple[bool, int, int, List[int], CalibrationMode, int]:
        raise CouldNotCalibrateError('Could not calibrate',
                                     reading.parameters.led_number,
                                     reading.parameters.integration_time,
                                     reading.parameters.intensity)
