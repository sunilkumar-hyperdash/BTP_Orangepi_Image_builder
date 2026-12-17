from __future__ import annotations

from dataclasses import dataclass
from math import floor, ceil

from polypie import polymorphic

Centimeter = float
MicroLiter = int
Step = int
EncoderStep = int
Millisecond = int
Microsecond = int
Adu = int
Second = float
MonotonicTimestamp = Second
MilliAmperes = int
Grams = int


@dataclass(frozen=True)
class Volume:
    __volume_in_microliters: MicroLiter

    @staticmethod
    def microliters(microliters: int) -> Volume:
        return Volume(floor(microliters))

    @staticmethod
    def milliliters(milliliters: float) -> Volume:
        return Volume(floor(milliliters * 1_000))

    @staticmethod
    def liters(liters: float) -> Volume:
        return Volume(floor(liters * 1_000_000))

    @polymorphic
    def __mul__(self, multiplier: int) -> Volume:
        return Volume(self.__volume_in_microliters * multiplier)

    @polymorphic
    def __add__(self, added_volume: Volume) -> Volume:
        return Volume(self.__volume_in_microliters + added_volume.__volume_in_microliters)

    @polymorphic
    def __sub__(self, subtracted_volume: Volume) -> Volume:
        return Volume(self.__volume_in_microliters - subtracted_volume.__volume_in_microliters)

    @polymorphic
    def __mul__(self, percentage: Percent) -> Volume:
        return Volume(floor(percentage.apply(to=self.__volume_in_microliters)))

    def __lt__(self, other: Volume) -> bool:
        return self.__volume_in_microliters < other.__volume_in_microliters

    def __gt__(self, other: Volume) -> bool:
        return self.__volume_in_microliters > other.__volume_in_microliters

    def percent_of(self, another_volume: Volume) -> Percent:
        return Percent(self.__volume_in_microliters * 100 / another_volume.__volume_in_microliters)

    def as_microliter(self) -> int:
        return self.__volume_in_microliters

    def serialize(self) -> str:
        return str(self.__volume_in_microliters)


@dataclass(frozen=True)
class Weight:
    __weight_in_grams: int

    @staticmethod
    def grams(grams: int) -> Weight:
        return Weight(grams)

    @staticmethod
    def kilograms(kilograms: float) -> Weight:
        return Weight(floor(kilograms * 1_000))

    def __add__(self, other: Weight) -> Weight:
        return Weight(self.__weight_in_grams + other.__weight_in_grams)

    def __sub__(self, other: Weight) -> Weight:
        return Weight(self.__weight_in_grams - other.__weight_in_grams)

    def __ge__(self, other: Weight) -> bool:
        return self.__weight_in_grams >= other.__weight_in_grams

    def as_kilograms(self) -> float:
        return self.__weight_in_grams / 1_000

    def to_volume(self, density: float) -> Volume:
        return Volume.liters(self.as_kilograms() / density)


@dataclass(frozen=True)
class Percent:
    __percentage: float

    def serialize(self) -> str:
        has_decimals = floor(self.__percentage) != ceil(self.__percentage)
        return "{:.2f}".format(self.__percentage) if has_decimals else str(self.__percentage)

    def apply(self, to: float) -> float:
        return to * self.__percentage / 100


@dataclass(frozen=True)
class Time:
    __time_in_milliseconds: float

    @staticmethod
    def seconds(seconds: float) -> "Time":
        return Time(seconds * 1000)

    @staticmethod
    def milliseconds(milliseconds: int) -> "Time":
        return Time(milliseconds)

    def as_seconds(self) -> float:
        return self.__time_in_milliseconds / 1000

    def as_milliseconds(self) -> float:
        return self.__time_in_milliseconds
