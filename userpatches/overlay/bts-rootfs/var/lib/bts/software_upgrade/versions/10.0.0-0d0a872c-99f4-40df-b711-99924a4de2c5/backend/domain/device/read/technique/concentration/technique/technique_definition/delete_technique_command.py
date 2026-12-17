import datetime
from dataclasses import dataclass, field

from common.cqrs.effects import Command
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class DeleteTechniqueDefinitionCommand(Command):
    technique_id: TechniqueId
    deleted_at: datetime = field(default_factory=lambda: datetime.datetime.now())
