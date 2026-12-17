from __future__ import annotations

from dataclasses import dataclass

from domain.device.read.technique.concentration.calculators.concentration_calculator import ConcentrationCalculator
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.concentration import Concentration
from domain.measure.absorbance.absorbance import Absorbance


@dataclass(frozen=True)
class FactorConcentrationCalculator(ConcentrationCalculator):
    factor: Factor

    def from_absorbance(self, absorbance: Absorbance) -> Concentration:
        return Concentration(self.factor.value * absorbance.value)
