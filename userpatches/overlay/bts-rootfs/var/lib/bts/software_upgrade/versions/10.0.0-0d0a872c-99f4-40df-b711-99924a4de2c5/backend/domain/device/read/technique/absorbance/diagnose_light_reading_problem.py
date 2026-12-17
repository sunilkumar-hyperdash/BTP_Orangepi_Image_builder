from enum import Enum

from domain.reading.light_reading import LightReading
from domain.reading.mono_dark_reading import MonoDarkReading


class LightReadingProblem(Enum):
    BEAM_COMPLETELY_OBSTRUCTED = 'BEAM_COMPLETELY_OBSTRUCTED'
    BEAM_PARTIALLY_OBSTRUCTED = 'BEAM_PARTIALLY_OBSTRUCTED'
    EMPTY_CUVETTE = 'EMPTY_CUVETTE'
    LED_ISSUE = 'LED_ISSUE'
    UNKNOWN = 'UNKNOWN'
    NONE = 'NONE'

    def serialize(self) -> str:
        return self.name


def diagnose_baseline_problem(light_reading: LightReading) -> LightReadingProblem:
    minimum_normal_reference_phd_reading = 180000  # Usually it is ~350k except for 340nm which is around 200k
    if light_reading.photodiode_2 < minimum_normal_reference_phd_reading:
        return LightReadingProblem.LED_ISSUE
    elif light_reading.photodiode_1 < 4500 and light_reading.photodiode_2 > minimum_normal_reference_phd_reading:
        return LightReadingProblem.BEAM_COMPLETELY_OBSTRUCTED
    elif light_reading.photodiode_1 < 7000 and light_reading.photodiode_2 > minimum_normal_reference_phd_reading:
        return LightReadingProblem.EMPTY_CUVETTE
    elif light_reading.photodiode_2 > minimum_normal_reference_phd_reading:
        return LightReadingProblem.BEAM_PARTIALLY_OBSTRUCTED
    else:
        return LightReadingProblem.UNKNOWN


def diagnose_sample_reading_problem_deprecated(
        dark: MonoDarkReading,
        light_reading: LightReading) -> LightReadingProblem:
    minimum_normal_reference_phd_reading = 180000  # Usually it is ~350k except for 340nm which is around 200k
    safety_noise_value = 100
    if light_reading.photodiode_2 < minimum_normal_reference_phd_reading:
        return LightReadingProblem.LED_ISSUE
    elif light_reading.photodiode_1 <= dark.photodiode_1 + safety_noise_value \
            and light_reading.photodiode_2 > minimum_normal_reference_phd_reading:
        return LightReadingProblem.BEAM_COMPLETELY_OBSTRUCTED
    else:
        return LightReadingProblem.NONE


def diagnose_sample_reading_problem(light_reading: LightReading) -> str:
    minimum_normal_reference_phd_reading = 30000
    if light_reading.photodiode_2 < minimum_normal_reference_phd_reading:
        return (LightReadingProblem.LED_ISSUE.serialize() +
                f' (Reference PD: {light_reading.photodiode_2}) is lower than {minimum_normal_reference_phd_reading}')
    return LightReadingProblem.NONE.serialize()
