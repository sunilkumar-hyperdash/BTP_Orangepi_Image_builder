from __future__ import annotations

from dataclasses import field, dataclass, replace
from typing import List, Tuple

from polypie import polymorphic

from common.cqrs.effects import Effect
from common.time.clock.domain.clock import Clock
from domain.device.read.technique.baseline.concentration_baseline_measured import ConcentrationBaselineMeasured
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.light_reading import LightReading
from domain.reading.light_reading_parameters import LightReadingParameters
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class Baseline:
    clock: Clock
    parameters: LightReadingParameters
    reading_id: ReadingId
    reading: LightReading = field(default=None)
    reading_type: ReadingType = field(default=None)
    reading_mode: ReadingMode = field(default=None)

    def __post_init__(self):
        if self.reading_type is None:
            object.__setattr__(self, 'reading_type', ReadingType.BASELINE)

    @polymorphic
    def set_reading_parameters(self, parameters: LedReadingParameters):
        return replace(self, parameters=parameters, reading_mode=ReadingMode.MONOCHROMATIC)

    @polymorphic
    def set_reading_parameters(self, parameters: BiChromaticReadingParameters):
        return replace(self, parameters=parameters, reading_mode=ReadingMode.BICHROMATIC)

    @polymorphic
    def add_reading(self, reading: MonoChromaticLightReading) -> Tuple[Baseline, List[Effect]]:
        if self.reading_mode == ReadingMode.BICHROMATIC:
            raise RuntimeError('Trying to use a monochromatic baseline reading in a bichromatic measure')
        return replace(self, reading=reading), []

    @polymorphic
    def add_reading(self, reading: BiChromaticLightReading) -> Tuple[Baseline, List[Effect]]:
        if self.reading_mode == ReadingMode.MONOCHROMATIC:
            raise RuntimeError('Trying to use a bichromatic baseline reading in a monochromatic measure')
        return replace(self, reading=reading), []

    def calculate(self):
        return self, [ConcentrationBaselineMeasured(reading_id=self.reading_id, valid=True)]

    def done(self) -> bool:
        return self.reading is not None
