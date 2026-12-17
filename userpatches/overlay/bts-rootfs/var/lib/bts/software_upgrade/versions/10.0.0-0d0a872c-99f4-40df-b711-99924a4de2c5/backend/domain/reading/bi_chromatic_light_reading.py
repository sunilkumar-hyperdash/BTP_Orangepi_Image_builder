from dataclasses import dataclass

from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.reading import Reading


@dataclass(frozen=True)
class BiChromaticLightReading(Reading):
    main: MonoChromaticLightReading
    reference: MonoChromaticLightReading
