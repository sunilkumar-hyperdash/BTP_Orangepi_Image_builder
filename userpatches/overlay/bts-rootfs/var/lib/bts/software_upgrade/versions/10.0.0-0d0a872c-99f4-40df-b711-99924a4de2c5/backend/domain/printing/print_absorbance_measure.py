from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.measure.absorbance.absorbance import Absorbance


@dataclass(frozen=True)
class PrintAbsorbanceMeasure(Command):
    parameters: AbsorbanceReadingParameters
    result: Absorbance
