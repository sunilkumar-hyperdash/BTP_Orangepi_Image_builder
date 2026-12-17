from __future__ import annotations

from dataclasses import dataclass, field, InitVar
from decimal import Decimal
from math import log10

from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.mono_dark_reading import MonoDarkReading


@dataclass(frozen=True)
class Absorbance:
    value: float = field(init=False)
    _provided_value: InitVar[float] = 0.0

    def __post_init__(self, _provided_value):
        adjusted_value = float(Decimal(_provided_value).quantize(Decimal('1.00000')))
        object.__setattr__(self, 'value', adjusted_value)

    def serialize(self) -> float:
        return self.value

    def __sub__(self, other):
        return Absorbance(self.value - other.value)

    def __add__(self, other):
        return Absorbance(self.value + other.value)

    def __truediv__(self, other):
        return Absorbance(self.value / other.value)

    def __gt__(self, other):
        return self.value > other.value

    def __lt__(self, other):
        return self.value < other.value

    def __le__(self, other):
        return self.value <= other.value

    def __ge__(self, other):
        return self.value >= other.value

    @staticmethod
    def from_readings(dark: MonoDarkReading, baseline: MonoChromaticLightReading,
                      target: MonoChromaticLightReading) -> Absorbance:
        return Absorbance(log10(
            ((baseline.photodiode_1 - dark.photodiode_1) / (target.photodiode_1 - dark.photodiode_1)
             * (target.photodiode_2 - dark.photodiode_2) / (baseline.photodiode_2 - dark.photodiode_2))))
