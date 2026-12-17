from typing import Tuple

from domain.constants.leds import SATURATED_ADUS
from domain.device.read.technique.baseline.calibrator.calibrate_to_980k import CouldNotCalibrateError
from domain.device.read.technique.baseline.calibrator.calibrator import Calibrator, CalibrationMode
from domain.math.functions import slope_intercept
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.unit_types import Adu, Microsecond

INITIAL_INTEGRATION_TIME_IN_MICROSECONDS = 2000
INITIAL_LED_INTENSITY = 100
COARSE_MODE_INTEGRATION_TIME_DELTA_IN_MICROSECONDS = 1000
FINE_MODE_INITIALIZE_INTENSITY_DELTA = 5
NEXT_READING_VALUE_NULL_VALUE = -1
INTEGRATION_TIME_LOWER_LIMIT_IN_MICROSECONDS = 2000
INTEGRATION_TIME_UPPER_LIMIT_IN_MICROSECONDS = 100000
LED_INTENSITY_LOWER_LIMIT = 64
LED_INTENSITY_UPPER_LIMIT = 127


class CalibrateToVariableCounts(Calibrator):

    def __is_saturated(self, adus: Adu) -> bool:
        return adus >= SATURATED_ADUS

    def calibrate(self,
                  calibration_counts_target: int,
                  reading: MonoChromaticLightReading,
                  calibration_sequence: dict,
                  calibration_mode: CalibrationMode,
                  iterations: int) \
            -> Tuple[bool, Microsecond, int, dict, CalibrationMode, int]:
        done: bool = False

        if calibration_mode != CalibrationMode.COARSE and calibration_mode != CalibrationMode.FINE:
            raise ValueError('Unknown calibration mode: ' + calibration_mode.name)

        iterations += 1
        if self.__check_max_iterations_reached(iterations):
            raise CouldNotCalibrateError(f'Max iterations ({iterations}) reached',
                                         reading.parameters.led_number,
                                         reading.parameters.integration_time,
                                         reading.parameters.intensity)

        if self.__check_integration_time_out_of_range(reading):
            raise CouldNotCalibrateError(
                f'Integration time ({reading.parameters.integration_time}) out of range '
                f'({INTEGRATION_TIME_LOWER_LIMIT_IN_MICROSECONDS}, {INTEGRATION_TIME_UPPER_LIMIT_IN_MICROSECONDS})',
                                         reading.parameters.led_number,
                                         reading.parameters.integration_time,
                                         reading.parameters.intensity)

        if self.__check_led_intensity_out_of_range(reading):
            raise CouldNotCalibrateError(
                f'LED intensity ({reading.parameters.intensity}) out of range '
                f'({LED_INTENSITY_LOWER_LIMIT}, {LED_INTENSITY_UPPER_LIMIT})',
                                         reading.parameters.led_number,
                                         reading.parameters.integration_time,
                                         reading.parameters.intensity)

        calibration_sequence = self.__add_reading_value_to_sequence(reading, calibration_sequence, calibration_mode)
        next_reading_value = self.__get_next_value(calibration_counts_target,
                                                   calibration_sequence,
                                                   calibration_mode,
                                                   reading)

        next_integration_time: Microsecond = 0
        next_intensity: int = 0
        if calibration_mode == CalibrationMode.COARSE:
            next_integration_time = next_reading_value
            next_intensity = reading.parameters.intensity
        if calibration_mode == CalibrationMode.FINE:
            next_integration_time = reading.parameters.integration_time
            next_intensity = next_reading_value

        if not self.__check_already_treated_reading(next_reading_value, calibration_sequence):
            calibration_sequence = self.__add_next_reading_value_to_sequence(next_reading_value, calibration_sequence)
        else:
            if calibration_mode == CalibrationMode.COARSE:
                calibration_mode = CalibrationMode.FINE
                calibration_sequence, next_intensity = self.__init_calibration_sequence_for_fine_mode(
                    calibration_counts_target, reading, calibration_sequence)
            elif calibration_mode == calibration_mode.FINE:
                done = True

        return done, \
            next_integration_time, \
            next_intensity, \
            calibration_sequence, \
            calibration_mode, \
            iterations

    # region Private methods

    def __check_max_iterations_reached(self, iterations: int) -> bool:
        return iterations > 10

    def __check_integration_time_out_of_range(self, reading: MonoChromaticLightReading) -> bool:
        return reading.parameters.integration_time < INTEGRATION_TIME_LOWER_LIMIT_IN_MICROSECONDS or \
            reading.parameters.integration_time > INTEGRATION_TIME_UPPER_LIMIT_IN_MICROSECONDS

    def __check_led_intensity_out_of_range(self, reading: MonoChromaticLightReading) -> bool:
        return reading.parameters.intensity < LED_INTENSITY_LOWER_LIMIT or \
            reading.parameters.intensity > LED_INTENSITY_UPPER_LIMIT

    def __add_reading_value_to_sequence(self,
                                        reading: MonoChromaticLightReading,
                                        calibration_sequence: dict,
                                        calibration_mode: CalibrationMode) -> dict:
        key_of_value: int = 0
        if calibration_mode == CalibrationMode.COARSE:
            key_of_value = reading.parameters.integration_time
        if calibration_mode == CalibrationMode.FINE:
            key_of_value = reading.parameters.intensity

        calibration_sequence[key_of_value] = reading.photodiode_1
        return calibration_sequence

    def __add_next_reading_value_to_sequence(self,
                                             next_reading_value: int,
                                             calibration_sequence: dict) -> dict:
        calibration_sequence[next_reading_value] = NEXT_READING_VALUE_NULL_VALUE
        return calibration_sequence

    def __get_next_value(self,
                         target_point: int,
                         calibration_sequence: dict,
                         calibration_mode: CalibrationMode,
                         reading: MonoChromaticLightReading):
        if self.__is_saturated(reading.photodiode_1):
            if calibration_mode == CalibrationMode.COARSE:
                next_value = reading.parameters.integration_time - COARSE_MODE_INTEGRATION_TIME_DELTA_IN_MICROSECONDS
                return self.__get_integration_time(next_value)
            return reading.parameters.intensity - FINE_MODE_INITIALIZE_INTENSITY_DELTA

        sorted_calibration_sequence = sorted(calibration_sequence.items())
        points = [[key, value] for key, value in sorted_calibration_sequence]
        try:
            slope, intercept = slope_intercept(points)
            if slope == 0:
                raise CouldNotCalibrateError(
                    message='Error in calculation: Slope is zero',
                    led_number=reading.parameters.led_number,
                    integration_time=reading.parameters.integration_time,
                    led_intensity=reading.parameters.intensity)
        except Exception as e:
            error_message = (
                f'Error in calculation: {e.args[0]}' if isinstance(e, ValueError) else e
            )
            raise CouldNotCalibrateError(
                message=error_message,
                led_number=reading.parameters.led_number,
                integration_time=reading.parameters.integration_time,
                led_intensity=reading.parameters.intensity)

        next_value = (target_point - intercept) / slope
        if calibration_mode == CalibrationMode.COARSE:
            next_value = self.__get_integration_time(next_value)
        else:
            next_value = int(round(next_value, 0))
        if self.__check_already_treated_saturated_reading(next_value, calibration_sequence):
            if calibration_mode == CalibrationMode.COARSE:
                next_value = reading.parameters.integration_time
            else:
                next_value = reading.parameters.intensity
        return next_value

    def __get_integration_time(self, value: float) -> int:
        integration_time = int(round(value, -2))
        if integration_time > INTEGRATION_TIME_UPPER_LIMIT_IN_MICROSECONDS:
            integration_time = INTEGRATION_TIME_UPPER_LIMIT_IN_MICROSECONDS
        if integration_time < INTEGRATION_TIME_LOWER_LIMIT_IN_MICROSECONDS:
            integration_time = INTEGRATION_TIME_LOWER_LIMIT_IN_MICROSECONDS
        return integration_time

    def __check_already_treated_saturated_reading(self,
                                                  target_value,
                                                  calibration_sequence: dict) -> bool:
        if target_value in calibration_sequence and self.__is_saturated(int(calibration_sequence[target_value])):
            return True
        return False

    def __check_already_treated_reading(self,
                                        next_reading_value: int,
                                        calibration_sequence: dict) -> bool:
        return next_reading_value in calibration_sequence and \
            calibration_sequence[next_reading_value] != NEXT_READING_VALUE_NULL_VALUE

    def __init_calibration_sequence_for_fine_mode(self,
                                                  calibration_counts_target: int,
                                                  reading: MonoChromaticLightReading,
                                                  calibration_sequence: dict) -> (dict, int):
        calibration_sequence.clear()
        calibration_sequence = self.__add_reading_value_to_sequence(reading, calibration_sequence, CalibrationMode.FINE)
        next_intensity_value = self.__get_next_intensity_value_for_fine_mode_init(calibration_counts_target, reading)
        calibration_sequence = self.__add_next_reading_value_to_sequence(next_intensity_value, calibration_sequence)
        return calibration_sequence, next_intensity_value

    def __get_next_intensity_value_for_fine_mode_init(self,
                                                      calibration_counts_target: int,
                                                      reading: MonoChromaticLightReading) -> int:
        if reading.photodiode_1 > calibration_counts_target:
            return INITIAL_LED_INTENSITY - FINE_MODE_INITIALIZE_INTENSITY_DELTA
        else:
            return INITIAL_LED_INTENSITY + FINE_MODE_INITIALIZE_INTENSITY_DELTA

    # endregion
