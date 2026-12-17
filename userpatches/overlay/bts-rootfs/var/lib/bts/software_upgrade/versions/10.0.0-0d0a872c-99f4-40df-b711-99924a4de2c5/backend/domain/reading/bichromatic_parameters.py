from dataclasses import dataclass

from domain.reading.led_reading_parameters import LedReadingParameters


@dataclass
class BiChromaticReadingParameters:
    main: LedReadingParameters
    reference: LedReadingParameters
