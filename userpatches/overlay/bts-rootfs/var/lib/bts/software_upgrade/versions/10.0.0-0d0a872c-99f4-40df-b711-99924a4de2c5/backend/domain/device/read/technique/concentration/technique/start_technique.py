from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class StartTechnique(Command):
    technique_id: TechniqueId
