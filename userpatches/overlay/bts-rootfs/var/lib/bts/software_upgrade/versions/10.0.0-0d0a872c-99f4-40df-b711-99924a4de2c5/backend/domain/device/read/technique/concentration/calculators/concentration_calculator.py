from __future__ import annotations

import abc
from abc import abstractmethod

from domain.device.read.technique.concentration.concentration import Concentration
from domain.measure.absorbance.absorbance import Absorbance


class ConcentrationCalculator(abc.ABC):
    @abstractmethod
    def from_absorbance(self, absorbance: Absorbance) -> Concentration:
        pass
