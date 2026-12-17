from typing import List, Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.read.technique.concentration.technique.technique_definition.queries import \
    GetAllTechniqueDefinitionsQuery, \
    GetOneTechniqueDefinitionQuery
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition

logger = get_logger(__name__)


class AllTechniqueDefinitionsGetter(QueryHandler):
    @inject
    def __init__(self, technique_repository: TechniqueDefinitionsRepository):
        self.technique_definitions_repository = technique_repository

    def execute(self, query: GetAllTechniqueDefinitionsQuery) -> Dict[str, Dict[str, List[TechniqueDefinition]]]:
        return {'techniques': {obj.id.contents.__str__(): ascustomdict(obj) for obj in
                               self.technique_definitions_repository.all() if not obj.deleted}}


class OneTechniqueDefinitionsGetter(QueryHandler):
    @inject
    def __init__(self, technique_repository: TechniqueDefinitionsRepository):
        self.technique_repository = technique_repository

    def execute(self, query: GetOneTechniqueDefinitionQuery) -> Dict[str, TechniqueDefinition]:
        return {'technique': ascustomdict(self.technique_repository.by_id(technique_id=query.technique_id))}
