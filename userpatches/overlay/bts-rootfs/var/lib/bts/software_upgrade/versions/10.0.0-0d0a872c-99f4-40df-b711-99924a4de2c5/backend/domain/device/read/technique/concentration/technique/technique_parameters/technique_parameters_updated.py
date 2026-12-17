from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters


@dataclass(frozen=True)
class TechniqueParametersUpdated(Event):
    parameters: TechniqueParameters
