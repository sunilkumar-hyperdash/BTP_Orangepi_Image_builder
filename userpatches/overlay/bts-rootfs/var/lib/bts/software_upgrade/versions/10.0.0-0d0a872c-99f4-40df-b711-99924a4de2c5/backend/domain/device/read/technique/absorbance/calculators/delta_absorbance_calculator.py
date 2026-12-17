from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Union, List

from polypie import polymorphic

from domain.device.read.technique.absorbance.calculators.absorbance_calculator import AbsorbanceCalculator, Issue
from domain.device.read.technique.absorbance.exceptions.invalid_reading_combination import InvalidReadingCombination
from domain.device.read.technique.concentration.technique.technique_definition.types import ReactionTypes
from domain.math.comparators import is_approximately
from domain.math.functions import mean
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading


@dataclass(frozen=True)
class DeltaAbsorbanceCalculator(AbsorbanceCalculator):
    initial_absorbance_limit: Absorbance = field(default=None)
    reaction_type: ReactionTypes = field(default=None)
    seconds_reading: int = field(default=None)
    samples: List[Absorbance] = field(default_factory=lambda: [])

    __DELTA_ABSORBANCE_READINGS_PER_MINUTE = 60
    __SECONDS_UNTIL_NEXT_READING = 1

    def __post_init__(self):
        if self.seconds_reading is None:
            raise RuntimeError('Can not instantiate kinetic absorbance without specifying reading time')
        if self.reaction_type is None:
            raise RuntimeError('Can not instantiate kinetic absorbance without specifying a reaction type')

    @polymorphic
    def add_sample(self,
                   sample: Union[MonoChromaticLightReading, BiChromaticLightReading]) -> DeltaAbsorbanceCalculator:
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
        return len(self.samples) == self.seconds_reading / 60 * self.__DELTA_ABSORBANCE_READINGS_PER_MINUTE + 1

    def find_issues(self) -> List[Issue]:
        issues = []
        if self.initial_absorbance_limit is not None and len(self.samples) >= 1:
            if self.reaction_type == ReactionTypes.DECREASING and self.samples[0] < self.initial_absorbance_limit:
                issues += [Issue.OUTSIDE_INITIAL_ABSORBANCE_LIMIT]
            elif self.reaction_type == ReactionTypes.INCREASING and self.samples[0] > self.initial_absorbance_limit:
                issues += [Issue.OUTSIDE_INITIAL_ABSORBANCE_LIMIT]
        deltas = self._calculate_absorbance_deltas()
        mean_absorbance = self.__mean_delta_absorbance() if len(deltas) > 0 else Absorbance(0)
        if mean_absorbance.value > 0.09 and not all(
                map(lambda delta: is_approximately((delta / mean_absorbance).value, 1, 0.2), deltas)):
            issues += [Issue.SUBSTRATE_DEPLETED]
        issues.sort(key=lambda x: x.name)
        return issues

    def calculate(self) -> Absorbance:
        if not self.is_done():
            raise RuntimeError('Trying to calculate Kinetic absorbance delta before reading time is over')
        return self.__mean_delta_absorbance()

    def partial_result(self) -> Absorbance:
        return self.samples[-1]

    def time_until_next_reading(self) -> int:
        return self.__SECONDS_UNTIL_NEXT_READING

    def __mean_delta_absorbance(self) -> Absorbance:
        return Absorbance(mean(list(map(lambda x: x.value, self._calculate_absorbance_deltas()))))

    def _calculate_absorbance_deltas(self):
        deltas = []
        for minute in range(int(self.seconds_reading / 60)):
            initial = max(0, minute * self.__DELTA_ABSORBANCE_READINGS_PER_MINUTE)
            final = ((minute + 1) * self.__DELTA_ABSORBANCE_READINGS_PER_MINUTE)
            if final < len(self.samples):
                is_decreasing = self.reaction_type == ReactionTypes.DECREASING
                delta = (self.samples[initial] - self.samples[final]) if is_decreasing else (
                        self.samples[final] - self.samples[initial])
                deltas.append(delta)
        return deltas

    def final_reaction_absorbance(self) -> Absorbance:
        if self.is_done():
            return self.samples[-1]
        else:
            raise RuntimeError('Trying to get final absorbance before reaction is done')
