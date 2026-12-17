from injector import inject

from adapter.output.ascustomdict import ascustomdict
from domain.device.read.technique.concentration.technique.technique_parameters.get_technique_parameters_query import \
    GetTechniqueParametersQuery
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository


class TechniqueParametersGetter:
    @inject
    def __init__(self, technique_parameters_repository: TechniqueParametersRepository):
        self.technique_parameters_repository = technique_parameters_repository

    def execute(self, query: GetTechniqueParametersQuery):
        return {'parameters': ascustomdict(
            self.technique_parameters_repository.search_by_id(query.technique_id) or TechniqueParameters(
                technique_id=query.technique_id))}
