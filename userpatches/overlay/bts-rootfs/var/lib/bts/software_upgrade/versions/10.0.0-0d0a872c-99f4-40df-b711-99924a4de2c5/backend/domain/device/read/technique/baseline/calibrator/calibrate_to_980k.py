from typing import List, Tuple

from domain.device.read.technique.baseline.calibrator.calibrator import Calibrator, CalibrationMode
from domain.math.comparators import is_approximately
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.unit_types import Microsecond


class CouldNotCalibrateError(RuntimeError):
    def __init__(self,
                 message: str,
                 led_number: int,
                 integration_time: Microsecond,
                 led_intensity: int):
        super().__init__(self, message)
        self.led_number = led_number
        self.integration_time = integration_time
        self.led_intensity = led_intensity


class CalibrateTo980k(Calibrator):
    def is_oscillating(self, sequence: List[int]) -> bool:
        return sequence == [1, -1, 1] or sequence == [-1, 1, -1]

    def calibrate(self,
                  calibration_counts_target: int,
                  reading: MonoChromaticLightReading,
                  calibration_sequence: List[int],
                  calibration_mode: CalibrationMode,
                  iterations: int) -> Tuple[bool, Microsecond, int, List[int], CalibrationMode, int]:
        done: bool = False
        integration_time = reading.parameters.integration_time
        led_intensity = reading.parameters.intensity
        if is_approximately(reading.photodiode_1, 980000, 5000):
            done = True
        else:
            delta = -1 if reading.photodiode_1 > 980000 else 1
            calibration_sequence.append(delta)
            calibration_sequence = calibration_sequence[-3:]

            if self.is_oscillating(calibration_sequence) and calibration_mode == CalibrationMode.COARSE:
                calibration_mode = CalibrationMode.FINE
                calibration_sequence = []
            elif self.is_oscillating(calibration_sequence) and calibration_mode == CalibrationMode.FINE:
                done = True

            if not done and calibration_mode == CalibrationMode.COARSE:
                integration_time += delta
                if integration_time == 1 or integration_time == 100:
                    calibration_mode = CalibrationMode.FINE

            elif not done and calibration_mode == CalibrationMode.FINE:
                led_intensity += delta
                if led_intensity == 0 or led_intensity > 250:
                    calibration_mode = CalibrationMode.COARSE
                    led_intensity = 125

            if integration_time > 100 and led_intensity == 255:
                raise CouldNotCalibrateError('Upper limits reached',
                                             reading.parameters.led_number,
                                             integration_time,
                                             led_intensity)
            if led_intensity == 0 and integration_time == 1:
                raise CouldNotCalibrateError('Lower limits reached',
                                             reading.parameters.led_number,
                                             integration_time,
                                             led_intensity)
        iterations += 1
        if iterations > 100:
            raise CouldNotCalibrateError('Max iterations reached',
                                         reading.parameters.led_number,
                                         integration_time,
                                         led_intensity)

        return done, integration_time, led_intensity, calibration_sequence, calibration_mode, iterations
