from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Union, List

from polypie import polymorphic

from domain.device.read.technique.absorbance.calculators.absorbance_calculator import AbsorbanceCalculator, Issue
from domain.device.read.technique.absorbance.exceptions.invalid_reading_combination import InvalidReadingCombination
from domain.device.read.technique.concentration.technique.technique_definition.types import ReactionTypes
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


@dataclass(frozen=True)
class FixedTimeAbsorbanceCalculator(AbsorbanceCalculator):
    reaction_type: ReactionTypes = field(default=None)
    seconds_reading: int = field(default=None)
    samples: List[Absorbance] = field(default_factory=lambda: [])
    initial_absorbance_limit: Absorbance = field(default=None)

    def __post_init__(self):
        if self.seconds_reading is None:
            raise RuntimeError('Can not instantiate fixed time absorbance without specifying reading time')
        if self.reaction_type is None:
            raise RuntimeError('Can not instantiate fixed time absorbance without specifying a reaction type')

    @polymorphic
    def add_sample(self,
                   sample: Union[MonoChromaticLightReading, BiChromaticLightReading]) -> FixedTimeAbsorbanceCalculator:
        if self._is_light_reading_incompatible(self.baseline, sample):
            raise InvalidReadingCombination(f"Readings are not compatible: baseline: {self.baseline} sample: {sample}")
        if self.is_done():
            raise RuntimeError('All kinetic readings have already been supplied')
        return replace(self,
                       samples=self.samples + [
                           self._calculate_reading_absorbance(reading=sample,
                                                              sample_dark_reading=self.sample_dark)
                       ])

    def is_done(self) -> bool:
        readings_per_minute = 10
        return self.samples.__len__() >= self.seconds_reading / 60 * readings_per_minute + 1

    def calculate(self) -> Absorbance:
        if not self.is_done():
            raise RuntimeError('Trying to calculate fixed time absorbance before reading time is over')
        is_decreasing = self.reaction_type == ReactionTypes.DECREASING
        return self.samples[0] - self.samples[-1] if is_decreasing else self.samples[-1] - self.samples[0]

    def partial_result(self) -> Absorbance:
        return self.samples[-1]

    def time_until_next_reading(self) -> int:
        return 6

    def final_reaction_absorbance(self) -> Absorbance:
        if self.is_done():
            return self.samples[-1]
        else:
            raise RuntimeError('Trying to get final absorbance before reaction is done')

    def find_issues(self) -> List[Issue]:
        issues = []
        if self.initial_absorbance_limit is not None and len(self.samples) >= 1:
            if self.reaction_type == ReactionTypes.DECREASING and self.samples[0] < self.initial_absorbance_limit:
                issues += [Issue.OUTSIDE_INITIAL_ABSORBANCE_LIMIT]
            elif self.reaction_type == ReactionTypes.INCREASING and self.samples[0] > self.initial_absorbance_limit:
                issues += [Issue.OUTSIDE_INITIAL_ABSORBANCE_LIMIT]
        issues.sort(key=lambda x: x.name)
        return issues
