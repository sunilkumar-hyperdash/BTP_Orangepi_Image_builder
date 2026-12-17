from typing import Tuple, List

from injector import inject

from common.cqrs.command_bus.domain.command_handler import CommandHandler
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import UnknownTechnique
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_updated import \
    TechniqueDefinitionUpdated
from domain.device.read.technique.concentration.technique.technique_definition.update_technique_command import \
    UpdateTechniqueDefinitionCommand


class TechniqueDefinitionUpdater(CommandHandler):
    @inject
    def __init__(self, technique_repository: TechniqueDefinitionsRepository):
        self.technique_repository = technique_repository

    def execute(self, command: UpdateTechniqueDefinitionCommand) -> Tuple[TechniqueDefinition,
                                                                          List[TechniqueDefinitionUpdated]]:
        if not self.technique_repository.exists(command.technique_definition.id):
            raise UnknownTechnique('Technique %s not found' % command.technique_definition.id)
        current_technique_definition = self.technique_repository.by_id(command.technique_definition.id)
        changes = self._find_changes(current_technique_definition, command.technique_definition)

        return command.technique_definition, \
               [TechniqueDefinitionUpdated(
                   technique_definition=command.technique_definition,
                   updated_at=command.updated_at,
                   changed_properties=changes)]

    def _find_changes(self, current: TechniqueDefinition, new: TechniqueDefinition) -> List[str]:
        new_as_dict = new.__dict__
        return [key for (key, value) in current.__dict__.items() if value != new_as_dict.get(key)]
