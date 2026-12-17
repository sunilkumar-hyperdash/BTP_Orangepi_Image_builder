from dataclasses import replace
from typing import List, Tuple

from injector import inject

from common.cqrs.command_bus.domain.command_handler import CommandHandler
from domain.device.read.technique.concentration.technique.technique_definition.delete_technique_command import \
    DeleteTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import UnknownTechnique
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_deleted import \
    TechniqueDefinitionDeleted


class TechniqueDefinitionDeleter(CommandHandler):
    @inject
    def __init__(self, technique_repository: TechniqueDefinitionsRepository):
        self.technique_repository = technique_repository

    def execute(self, command: DeleteTechniqueDefinitionCommand) -> \
            Tuple[TechniqueDefinition, List[TechniqueDefinitionDeleted]]:
        if not self.technique_repository.exists(command.technique_id):
            raise UnknownTechnique('Technique %s not found' % command.technique_id)
        current_technique_definition = self.technique_repository.by_id(command.technique_id)
        deleted_technique_definition = replace(current_technique_definition, deleted=True)

        return deleted_technique_definition, [TechniqueDefinitionDeleted(technique_id=command.technique_id,
                                                                         deleted_at=command.deleted_at)]
