from dataclasses import dataclass, field
from typing import List, Optional

from apps.api.config.photometer_config import PhotometerConfig
from domain.math.straight_line import StraightLine
from domain.reading.led_reading_parameters import LedReadingParameters


@dataclass(frozen=True)
class LedParameters:
    wavelength: int
    parameters: LedReadingParameters


@dataclass(frozen=True)
class DeviceParameters:
    led_setup: List[LedParameters] = field(default_factory=lambda: [])
    sipping_speed: int = field(default=None)
    steps_by_10_ul: int = field(default=None)
    steps_until_cuvette: int = field(default=None)
    temperature_stabilization_time: int = field(default=None)
    washing_steps: int = field(default=None)
    washing_speed: int = field(default=None)
    thermal_system_calibration_straight_scaling_factor: Optional[float] = field(default=None)
    thermal_system_calibration_straight_shift: Optional[float] = field(default=None)
    software_upgrade_post_actions_pending: bool = field(default=False)

    def thermal_system_calibration_straight_line(self) -> Optional[StraightLine]:
        return StraightLine(self.thermal_system_calibration_straight_scaling_factor,
                            self.thermal_system_calibration_straight_shift) \
                if (self.thermal_system_calibration_straight_scaling_factor is not None and
                    self.thermal_system_calibration_straight_shift is not None) else None


def fetch_wavelength_info(wavelength: int, led_info: List[LedParameters]) -> LedReadingParameters:
    return next(filter(lambda one_led_info: one_led_info.wavelength == wavelength, led_info), None).parameters


def default_device_parameters(config: PhotometerConfig):
    return DeviceParameters(sipping_speed=20,
                            steps_until_cuvette=130,
                            steps_by_10_ul=4,
                            temperature_stabilization_time=300 if not config.fake_device_type() else 5,
                            led_setup=[LedParameters(wavelength=340,
                                                     parameters=LedReadingParameters(
                                                         led_number=0,
                                                         intensity=100,
                                                         integration_time=15000)),
                                       LedParameters(wavelength=405,
                                                     parameters=LedReadingParameters(
                                                         led_number=7,
                                                         intensity=200,
                                                         integration_time=10000)),
                                       LedParameters(wavelength=505,
                                                     parameters=LedReadingParameters(
                                                         led_number=5,
                                                         intensity=200,
                                                         integration_time=10000)),
                                       LedParameters(wavelength=535,
                                                     parameters=LedReadingParameters(
                                                         led_number=4,
                                                         intensity=100,
                                                         integration_time=15000)),
                                       LedParameters(wavelength=560,
                                                     parameters=LedReadingParameters(
                                                         led_number=1,
                                                         intensity=100,
                                                         integration_time=15000)),
                                       LedParameters(wavelength=600,
                                                     parameters=LedReadingParameters(
                                                         led_number=3,
                                                         intensity=200,
                                                         integration_time=10000)),
                                       LedParameters(wavelength=635,
                                                     parameters=LedReadingParameters(
                                                         led_number=6,
                                                         intensity=200,
                                                         integration_time=10000)),
                                       LedParameters(wavelength=670,
                                                     parameters=LedReadingParameters(
                                                         led_number=2,
                                                         intensity=100,
                                                         integration_time=15000)), ],
                            washing_steps=1000,
                            washing_speed=10,
                            thermal_system_calibration_straight_scaling_factor=None,
                            thermal_system_calibration_straight_shift=None
                            )
