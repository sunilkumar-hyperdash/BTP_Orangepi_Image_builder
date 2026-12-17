from dataclasses import dataclass, field
from typing import Optional

from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature


@dataclass
class AbsorbanceReadingParameters:
    main_wavelength: int
    reading_mode: ReadingMode
    sample_volume: int
    stabilization_time: int
    temperature: Temperature
    type: ReadingType
    reference_wavelength: Optional[int] = field(default=None)

    def __post_init__(self):
        if self.reading_mode == ReadingMode.BICHROMATIC and self.reference_wavelength is None:
            raise RuntimeError(f'Reference wavelength cannot be null on bichromatic readings {self}')
