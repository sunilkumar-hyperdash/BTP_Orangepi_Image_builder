from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters


@dataclass(frozen=True)
class BiChromaticBaselineCalibrated(Event):
    parameters: BiChromaticReadingParameters
