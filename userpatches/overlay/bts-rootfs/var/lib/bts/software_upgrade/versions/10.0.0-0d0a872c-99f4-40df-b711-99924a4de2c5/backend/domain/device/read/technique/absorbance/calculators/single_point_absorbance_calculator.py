from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Union, Optional, List

from polypie import polymorphic

from domain.device.read.technique.absorbance.calculators.absorbance_calculator import AbsorbanceCalculator, \
    AbsorbanceType, Issue
from domain.device.read.technique.absorbance.exceptions.invalid_reading_combination import InvalidReadingCombination
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


@dataclass(frozen=True)
class SinglePointAbsorbanceCalculator(AbsorbanceCalculator):
    sample: Union[MonoChromaticLightReading, BiChromaticLightReading, None] = field(default=None)
    type: Optional[AbsorbanceType, None] = field(default=None)

    @polymorphic
    def add_sample(self, sample: MonoChromaticLightReading) -> SinglePointAbsorbanceCalculator:
        if self.type != AbsorbanceType.MONOCHROMATIC or self._is_light_reading_incompatible(self.baseline, sample):
            raise InvalidReadingCombination(f"Readings are not compatible: baseline: {self.baseline} sample: {sample}")
        return replace(self, sample=sample)

    @polymorphic
    def add_sample(self, sample: BiChromaticLightReading) -> SinglePointAbsorbanceCalculator:
        if self.type != AbsorbanceType.BICHROMATIC or self._is_light_reading_incompatible(self.baseline, sample):
            raise InvalidReadingCombination(f"Readings are not compatible: baseline: {self.baseline} sample: {sample}")
        return replace(self, sample=sample)

    def is_done(self) -> bool:
        return self.sample is not None

    def calculate(self) -> Absorbance:
        if self.type == AbsorbanceType.MONOCHROMATIC:
            self._guard_sample_light_reading_is_ok(reading=self.sample)
            absorbance = self._calculate_monochromatic_absorbance(
                dark=self.dark,
                baseline=self.baseline,
                sample=self.sample,
                sample_dark_reading=self.sample_dark if self.sample_dark else None)
        else:
            self._guard_sample_light_reading_is_ok(reading=self.sample.main)
            absorbance_main = self._calculate_monochromatic_absorbance(
                dark=self.dark.main,
                baseline=self.baseline.main,
                sample=self.sample.main,
                sample_dark_reading=self.sample_dark.main if self.sample_dark else None)
            self._guard_sample_light_reading_is_ok(reading=self.sample.reference)
            absorbance_reference = self._calculate_monochromatic_absorbance(
                dark=self.dark.reference,
                baseline=self.baseline.reference,
                sample=self.sample.reference,
                sample_dark_reading=self.sample_dark.reference if self.sample_dark else None)
            absorbance = absorbance_main - absorbance_reference
        return Absorbance(absorbance)

    def partial_result(self) -> Absorbance:
        return self.calculate()

    def time_until_next_reading(self) -> int:
        raise RuntimeError('Asking for time until next reading on non dynamic measure does not look like a good idea.')

    def final_reaction_absorbance(self) -> Absorbance:
        if self.is_done():
            return self.calculate()
        else:
            raise RuntimeError('Trying to get final absorbance before reaction is done')

    def find_issues(self) -> List[Issue]:
        return []
