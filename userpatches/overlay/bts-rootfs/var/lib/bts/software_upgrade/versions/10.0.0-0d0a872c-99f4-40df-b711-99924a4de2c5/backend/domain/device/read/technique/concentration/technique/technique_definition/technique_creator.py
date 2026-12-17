from typing import Tuple, List, Union

from injector import inject

from common.cqrs.command_bus.domain.command_handler import CommandHandler
from domain.device.read.technique.concentration.technique.technique_definition.create_technique_command import \
    CreateTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import TechniqueAlreadyExists
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_created import \
    TechniqueDefinitionCreated
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_updated import \
    TechniqueDefinitionUpdated
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_created import \
    TechniqueParametersCreated


class TechniqueDefinitionCreator(CommandHandler):
    @inject
    def __init__(self, technique_repository: TechniqueDefinitionsRepository):
        self.technique_repository = technique_repository

    def execute(self, command: CreateTechniqueDefinitionCommand) -> Tuple[TechniqueDefinition, List[Union[TechniqueDefinitionCreated, TechniqueDefinitionUpdated]]]:
        if self.technique_repository.exists(command.technique_definition.id):
            raise TechniqueAlreadyExists('Technique %s already created' % command.technique_definition.id)

        return command.technique_definition, [
            TechniqueDefinitionCreated(
                technique_definition=command.technique_definition,
                created_at=command.created_at),
            TechniqueParametersCreated(
                technique_definition=command.technique_definition,
                updated_at=command.created_at,
                changed_properties=[])
        ]
