from __future__ import annotations

import abc
from abc import abstractmethod
from dataclasses import field, replace, dataclass
from enum import Enum
from math import log10
from typing import Union, Optional, List

from polypie import polymorphic

from domain.device.read.technique.absorbance.calculators.absorbance_calculation_error import AbsorbanceCalculationError
from domain.device.read.technique.absorbance.diagnose_light_reading_problem import LightReadingProblem, \
    diagnose_sample_reading_problem
from domain.device.read.technique.absorbance.exceptions.invalid_reading_combination import InvalidReadingCombination
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.bi_dark_reading import BiDarkReading
from domain.reading.dark_reading import DarkReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.mono_dark_reading import MonoDarkReading
from domain.reading.reading import Reading


class AbsorbanceType(Enum):
    MONOCHROMATIC = 'MONOCHROMATIC'
    BICHROMATIC = 'BICHROMATIC'


class Issue(Enum):
    SUBSTRATE_DEPLETED = 'SUBSTRATE_DEPLETED'
    OUTSIDE_INITIAL_ABSORBANCE_LIMIT = 'OUTSIDE_INITIAL_ABSORBANCE_LIMIT'
    OUTSIDE_NORMAL_RANGE = 'OUTSIDE_NORMAL_RANGE'
    OUTSIDE_HIGHER_RANGE = 'OUTSIDE_HIGHER_RANGE'
    OUTSIDE_MEASURABILITY_RANGE = 'OUTSIDE_MEASURABILITY_RANGE'
    OUTSIDE_FINAL_BLANK_REACTION_ABSORBANCE_LIMIT = 'OUTSIDE_FINAL_BLANK_REACTION_ABSORBANCE_LIMIT'

    def serialize(self) -> str:
        return self.name


@dataclass(frozen=True)
class AbsorbanceCalculator(abc.ABC):
    dark: Union[MonoDarkReading, BiDarkReading, None] = field(default=None)
    baseline: Union[MonoChromaticLightReading, BiChromaticLightReading, None] = field(default=None)
    sample_dark: Union[MonoDarkReading, BiDarkReading, None] = field(default=None)
    type: Optional[AbsorbanceType, None] = field(default=None)

    def add_dark(self, dark: DarkReading):
        return replace(self,
                       dark=dark,
                       type=AbsorbanceType.MONOCHROMATIC if type(dark) is MonoDarkReading
                       else AbsorbanceType.BICHROMATIC)

    @polymorphic
    def add_baseline(self, baseline: MonoChromaticLightReading):
        if self.type != AbsorbanceType.MONOCHROMATIC or self._is_dark_reading_incompatible(self.dark, baseline):
            raise InvalidReadingCombination(
                f'Dark reading and baseline reading are not compatible. dark: {self.dark}, baseline: {baseline}')
        return replace(self, baseline=baseline)

    @polymorphic
    def add_baseline(self, baseline: BiChromaticLightReading):
        if self.type != AbsorbanceType.BICHROMATIC \
                or self._is_dark_reading_incompatible(self.dark.main, baseline.main) \
                or self._is_dark_reading_incompatible(self.dark.reference, baseline.reference):
            raise InvalidReadingCombination(
                f'Dark reading and baseline reading are not compatible dark: {self.dark} baseline: {baseline}')
        return replace(self, baseline=baseline)

    @abstractmethod
    def add_sample(self, sample: Reading):
        pass

    def add_sample_dark(self, dark: DarkReading):
        return replace(self,
                       sample_dark=dark,
                       type=AbsorbanceType.MONOCHROMATIC if type(dark) is MonoDarkReading
                       else AbsorbanceType.BICHROMATIC)

    @abstractmethod
    def is_done(self):
        pass

    @abstractmethod
    def find_issues(self) -> List[Issue]:
        pass

    @abstractmethod
    def calculate(self) -> Absorbance:
        pass

    @abstractmethod
    def partial_result(self) -> Absorbance:
        pass

    @abstractmethod
    def time_until_next_reading(self) -> int:
        pass

    @abstractmethod
    def final_reaction_absorbance(self) -> Absorbance:
        pass

    def _calculate_reading_absorbance(self,
                                      reading: Union[MonoChromaticLightReading, BiChromaticLightReading],
                                      sample_dark_reading: Optional[MonoDarkReading]) -> Absorbance:
        if self.type == AbsorbanceType.MONOCHROMATIC:
            self._guard_sample_light_reading_is_ok(reading=reading)
            absorbance = self._calculate_monochromatic_absorbance(dark=self.dark,
                                                                  baseline=self.baseline,
                                                                  sample=reading,
                                                                  sample_dark_reading=sample_dark_reading)
        else:
            self._guard_sample_light_reading_is_ok(reading=reading.main)
            self._guard_sample_light_reading_is_ok(reading=reading.reference)
            absorbance_main = self._calculate_monochromatic_absorbance(dark=self.dark.main,
                                                                       baseline=self.baseline.main,
                                                                       sample=reading.main,
                                                                       sample_dark_reading=sample_dark_reading)
            absorbance_reference = self._calculate_monochromatic_absorbance(dark=self.dark.reference,
                                                                            baseline=self.baseline.reference,
                                                                            sample=reading.reference,
                                                                            sample_dark_reading=sample_dark_reading)
            absorbance = absorbance_main - absorbance_reference
        return Absorbance(absorbance)

    @staticmethod
    def _guard_sample_light_reading_is_ok(reading: MonoChromaticLightReading):
        result = diagnose_sample_reading_problem(light_reading=reading)
        if result != LightReadingProblem.NONE.serialize():
            raise AbsorbanceCalculationError(integration_time=reading.parameters.integration_time,
                                             led_intensity=reading.parameters.intensity,
                                             led_number=reading.parameters.led_number,
                                             possible_diagnose=result,
                                             main_photodiode_value=reading.photodiode_1,
                                             reference_photodiode_value=reading.photodiode_2)

    @staticmethod
    def _calculate_monochromatic_absorbance(dark: MonoDarkReading,
                                            baseline: MonoChromaticLightReading,
                                            sample: MonoChromaticLightReading,
                                            sample_dark_reading: Optional[MonoDarkReading] = None) -> float:
        try:
            if sample_dark_reading is not None:
                absorbance = log10(((baseline.photodiode_1 - dark.photodiode_1)
                                    / (sample.photodiode_1 - sample_dark_reading.photodiode_1)
                                    * (sample.photodiode_2 - sample_dark_reading.photodiode_2)
                                    / (baseline.photodiode_2 - dark.photodiode_2)))
            else:
                absorbance = log10(
                    ((baseline.photodiode_1 - dark.photodiode_1) / (sample.photodiode_1 - dark.photodiode_1)
                     * (sample.photodiode_2 - dark.photodiode_2) / (baseline.photodiode_2 - dark.photodiode_2)))
        except Exception as e:
            error_message = (f'Error in calculation: {e.args[0]}' if isinstance(e, ValueError) else e)
            raise AbsorbanceCalculationError(integration_time=sample.parameters.integration_time,
                                             led_intensity=sample.parameters.intensity,
                                             led_number=sample.parameters.led_number,
                                             possible_diagnose=error_message,
                                             main_photodiode_value=sample.photodiode_1,
                                             reference_photodiode_value=sample.photodiode_2)
        return absorbance

    @polymorphic
    def _is_dark_reading_incompatible(self, dark: MonoDarkReading,
                                      baseline: MonoChromaticLightReading) -> bool:
        return dark.integration_time != baseline.parameters.integration_time

    @polymorphic
    def _is_dark_reading_incompatible(self, dark: BiDarkReading, baseline: BiChromaticLightReading) -> bool:
        return (self._is_dark_reading_incompatible(dark.main, baseline.main)
                and self._is_dark_reading_incompatible(dark.reference, baseline.reference))

    @polymorphic
    def _is_light_reading_incompatible(self, baseline: MonoChromaticLightReading,
                                       sample: MonoChromaticLightReading) -> bool:
        return baseline.parameters != sample.parameters

    @polymorphic
    def _is_light_reading_incompatible(self, baseline: BiChromaticLightReading,
                                       sample: BiChromaticLightReading) -> bool:
        return (self._is_light_reading_incompatible(baseline.main, sample.main)
                and self._is_light_reading_incompatible(baseline.reference, sample.reference))

    @polymorphic
    def _is_light_reading_incompatible(self, baseline, sample) -> bool:
        if type(baseline) != type(sample):
            return False
