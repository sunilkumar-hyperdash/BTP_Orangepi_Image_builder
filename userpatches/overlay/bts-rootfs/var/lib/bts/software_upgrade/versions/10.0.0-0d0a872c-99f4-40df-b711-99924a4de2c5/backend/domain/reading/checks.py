from polypie import polymorphic

from domain.device.read.technique.baseline.calibrator.calibrate_to_980k import CouldNotCalibrateError
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


@polymorphic
def check_baseline_reading(baseline_reading: MonoChromaticLightReading):
    if baseline_reading.photodiode_2 > baseline_reading.photodiode_1:
        raise CouldNotCalibrateError(led_number=baseline_reading.parameters.led_number,
                                     integration_time=baseline_reading.parameters.integration_time,
                                     led_intensity=baseline_reading.parameters.intensity,
                                     message=f'Reference light ({baseline_reading.photodiode_2}) higher than '
                                             f'main light ({baseline_reading.photodiode_1})')


@polymorphic
def check_baseline_reading(baseline_reading: BiChromaticLightReading):
    if baseline_reading.main.photodiode_2 > baseline_reading.main.photodiode_1:
        raise CouldNotCalibrateError(led_number=baseline_reading.main.parameters.led_number,
                                     integration_time=baseline_reading.main.parameters.integration_time,
                                     led_intensity=baseline_reading.main.parameters.intensity,
                                     message=f'Reference light higher ({baseline_reading.main.photodiode_2}) than '
                                             f'main light in bichromatic '
                                             f'main reading ({baseline_reading.main.photodiode_1})')

    if baseline_reading.reference.photodiode_2 > baseline_reading.reference.photodiode_1:
        raise CouldNotCalibrateError(led_number=baseline_reading.reference.parameters.led_number,
                                     integration_time=baseline_reading.reference.parameters.integration_time,
                                     led_intensity=baseline_reading.reference.parameters.intensity,
                                     message=f'Reference light higher ({baseline_reading.reference.photodiode_2}) than '
                                             f'main light in bichromatic '
                                             f'reference reading ({baseline_reading.reference.photodiode_1})')
