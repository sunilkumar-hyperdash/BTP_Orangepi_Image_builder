from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import List

from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import AbsorbanceCalculator, \
    AbsorbanceType, Issue
from domain.device.read.technique.absorbance.exceptions.invalid_reading_combination import InvalidReadingCombination
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.technique.technique_definition.types import ReactionTypes
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading

logger = get_logger(__name__)


@dataclass(frozen=True)
class DifferentialAbsorbanceCalculator(AbsorbanceCalculator):
    seconds_between_readings: int = field(default=None)
    reaction_type: ReactionTypes = field(default=None)
    samples: List[Absorbance] = field(default_factory=lambda: [])
    volume_correction_factor: Factor = field(default=Factor(1.0))

    def __post_init__(self):
        if self.reaction_type is None:
            raise RuntimeError('Can not instantiate kinetic absorbance without specifying a reaction type')

    @polymorphic
    def add_sample(self, sample: MonoChromaticLightReading) -> DifferentialAbsorbanceCalculator:
        if self.type != AbsorbanceType.MONOCHROMATIC or self._is_light_reading_incompatible(self.baseline, sample):
            raise InvalidReadingCombination(f"Readings are not compatible: baseline: {self.baseline} sample: {sample}")
        if self.is_done():
            raise RuntimeError(f'All differential readings have already been supplied 2<{len(self.samples)}')
        return replace(self,
                       samples=self.samples + [
                           self._calculate_reading_absorbance(reading=sample,
                                                              sample_dark_reading=self.sample_dark)
                       ])

    @polymorphic
    def add_sample(self, sample: BiChromaticLightReading) -> DifferentialAbsorbanceCalculator:
        if self.type != AbsorbanceType.BICHROMATIC or self._is_light_reading_incompatible(self.baseline, sample):
            raise InvalidReadingCombination(f"Readings are not compatible: baseline: {self.baseline} sample: {sample}")
        if self.is_done():
            raise RuntimeError(f'All differential readings have already been supplied 2<{len(self.samples)}')
        return replace(self,
                       samples=self.samples + [
                           self._calculate_reading_absorbance(reading=sample,
                                                              sample_dark_reading=self.sample_dark)
                       ])

    def is_done(self) -> bool:
        return self.samples.__len__() == 2

    def calculate(self) -> Absorbance:
        if not self.is_done():
            raise RuntimeError(f'All differential readings have not been supplied 2>{len(self.samples)}')
        is_decreasing = self.reaction_type == ReactionTypes.DECREASING
        first_reading = self._apply_volume_correction_factor_to_reading(self.samples[0])
        second_reading = self.samples[1]
        return first_reading - second_reading if is_decreasing else second_reading - first_reading

    def _apply_volume_correction_factor_to_reading(self, reading: Absorbance) -> Absorbance:
        return Absorbance(reading.value * self.volume_correction_factor.value)

    def partial_result(self) -> Absorbance:
        return self.samples[-1] if self.samples.__len__() > 0 else Absorbance(0)

    def time_until_next_reading(self) -> int:
        return self.seconds_between_readings

    def final_reaction_absorbance(self) -> Absorbance:
        if self.is_done():
            return self.samples[-1]
        else:
            raise RuntimeError('Trying to get final absorbance before reaction is done')

    def find_issues(self) -> List[Issue]:
        return []
