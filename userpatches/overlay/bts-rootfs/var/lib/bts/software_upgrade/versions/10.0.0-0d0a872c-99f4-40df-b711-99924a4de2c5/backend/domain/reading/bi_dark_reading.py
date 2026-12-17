from dataclasses import dataclass

from domain.reading.mono_dark_reading import MonoDarkReading


@dataclass(frozen=True)
class BiDarkReading:
    main: MonoDarkReading
    reference: MonoDarkReading
