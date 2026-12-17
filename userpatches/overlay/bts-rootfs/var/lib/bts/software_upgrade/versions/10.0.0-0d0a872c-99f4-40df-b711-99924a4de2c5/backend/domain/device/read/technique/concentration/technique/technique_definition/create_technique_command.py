import datetime
from dataclasses import dataclass, field

from common.cqrs.effects import Command
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


@dataclass(frozen=True)
class CreateTechniqueDefinitionCommand(Command):
    technique_definition: TechniqueDefinition
    created_at: datetime = field(default_factory=lambda: datetime.datetime.now())
