import collections
from typing import Optional

from adapter.output.logging.log_config import CustomLogger, MODULE_EFFECTS, get_logger_by_key, MODULE_ABSORBANCE
from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.effects import Effect
from common.time.clock.domain.clock import Clock
from domain.device.read.device.new_dark_reading_available import NewDarkReadingAvailable
from domain.device.read.device.new_light_reading_available import NewLightReadingAvailable
from domain.device.read.device.new_reading import NewReading
from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.baseline.baseline_calibrated import BaselineCalibrated
from domain.device.read.technique.baseline.calibrate_baseline import CalibrateBaseline
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.temperature.events.temperature_changed import TemperatureChanged
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured

IGNORE_LOG_EFFECTS = [TemperatureChanged]
EXCLUSIVE_LOG_EFFECTS = [
    CalibrateBaseline,
    NewReading,
    NewDarkReadingAvailable,
    NewLightReadingAvailable,
    BaselineCalibrated,
    AbsorbanceMeasured,
    ConcentrationBlankMeasured,
    ConcentrationCalibrationMeasured,
    QualityControlMeasured,
    ConcentrationSampleMeasured
]
EFFECT_MAX_LOG_LENGTH = 2000


class EffectStore:
    def __init__(self,
                 max_len: Optional[int],
                 clock: Clock,
                 config: PhotometerConfig):
        self.__clock = clock
        self.__store = collections.deque(maxlen=max_len)
        self.__logger: CustomLogger = get_logger_by_key(key=MODULE_EFFECTS)
        self.__absorbance_logger: CustomLogger = get_logger_by_key(key=MODULE_ABSORBANCE)
        self.__config = config

    def append(self, effect: Effect):
        if effect is None:
            raise RuntimeError('appending a None effect')
        self.__write_log(effect=effect)
        self.__store.append(effect)

    def __write_log(self, effect: Effect):
        if not self.__config.log_effects:
            return
        if not self.__is_a_ignore_type(effect):
            effect_content = str(effect)
            if len(effect_content) > EFFECT_MAX_LOG_LENGTH:
                effect_content = effect_content[:EFFECT_MAX_LOG_LENGTH] + "...[truncated]"
            self.__logger.log_message(effect_content, "EFFECTS_LOG", "DEBUG")
        if self.__is_a_exclusive_type(effect):
            effect_content = str(effect)
            if len(effect_content) > EFFECT_MAX_LOG_LENGTH:
                effect_content = effect_content[:EFFECT_MAX_LOG_LENGTH] + "...[truncated]"
            self.__absorbance_logger.log_message(effect_content, "ABSORBANCE_EFFECTS_LOG", "DEBUG")

    @staticmethod
    def __is_a_ignore_type(effect: Effect):
        for ignore_type in IGNORE_LOG_EFFECTS:
            if isinstance(effect, ignore_type):
                return True
        return False

    @staticmethod
    def __is_a_exclusive_type(effect: Effect):
        for exclusive_type in EXCLUSIVE_LOG_EFFECTS:
            if isinstance(effect, exclusive_type):
                return True
        return False

    def __iter__(self):
        yield from self.__store

    def __len__(self):
        return len(self.__store)

    def clear(self):
        self.__store.clear()
