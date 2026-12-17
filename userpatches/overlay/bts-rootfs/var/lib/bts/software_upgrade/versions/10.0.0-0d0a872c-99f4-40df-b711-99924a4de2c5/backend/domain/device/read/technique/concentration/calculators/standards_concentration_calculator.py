from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from typing import List

from domain.device.read.technique.concentration.calculators.concentration_calculator import ConcentrationCalculator
from domain.device.read.technique.concentration.calculators.standard_absorbances_must_be_ascending_error import \
    StandardAbsorbancesMustBeInAscendingOrderError
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.technique_definition.types import CalibrationPointMeasure
from domain.measure.absorbance.absorbance import Absorbance


@dataclass(frozen=True)
class StandardsConcentrationCalculator(ConcentrationCalculator):
    calibration_points: List[CalibrationPointMeasure]

    def __post_init__(self):
        blank_calibration = CalibrationPointMeasure(0, Concentration(0), Absorbance(0))
        if self.calibration_points[0] != blank_calibration:
            object.__setattr__(self, 'calibration_points', [blank_calibration] + self.calibration_points)

    def from_absorbance(self, absorbance: Absorbance) -> Concentration:
        return self.__interpolate_concentration(absorbance)

    def factors(self) -> List[Factor]:
        factors, _, _ = self.__prepare_data()
        return list(map(lambda x: Factor(x), factors))

    def __interpolate_concentration(self, measured_absorbance: Absorbance):
        concentration = None
        absorbance = measured_absorbance.value
        factors, absorbance_standards, concentration_standards = self.__prepare_data()
        if absorbance < absorbance_standards[-1]:
            i = max(bisect_right(absorbance_standards, absorbance) - 1, 0)
            concentration = concentration_standards[i] + factors[i] * (absorbance - absorbance_standards[i])
        else:
            i = absorbance_standards.__len__() - 1
            concentration = concentration_standards[i] + factors[i - 1] * (absorbance - absorbance_standards[i])
        return Concentration(concentration)

    def __prepare_data(self):
        absorbance_standards = list(map(lambda point: point.absorbance.value, self.calibration_points))
        concentration_standards = list(map(lambda point: point.concentration.value, self.calibration_points))
        self.__guardStrictlyAscendingOrder(absorbance_standards)
        intervals = zip(absorbance_standards, absorbance_standards[1:], concentration_standards, concentration_standards[1:])
        factors = [(y2 - y1) / (x2 - x1) for x1, x2, y1, y2 in intervals]
        return factors, absorbance_standards, concentration_standards

    def __guardStrictlyAscendingOrder(self, x_list):
        if any(y - x <= 0 for x, y in zip(x_list, x_list[1:])):
            raise StandardAbsorbancesMustBeInAscendingOrderError(x_list)
