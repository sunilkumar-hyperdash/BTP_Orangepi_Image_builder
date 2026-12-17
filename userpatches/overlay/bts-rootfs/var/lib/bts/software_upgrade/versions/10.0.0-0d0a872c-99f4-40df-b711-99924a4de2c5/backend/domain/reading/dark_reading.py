from typing import Union

from domain.reading.bi_dark_reading import BiDarkReading
from domain.reading.mono_dark_reading import MonoDarkReading

DarkReading = Union[MonoDarkReading, BiDarkReading]
