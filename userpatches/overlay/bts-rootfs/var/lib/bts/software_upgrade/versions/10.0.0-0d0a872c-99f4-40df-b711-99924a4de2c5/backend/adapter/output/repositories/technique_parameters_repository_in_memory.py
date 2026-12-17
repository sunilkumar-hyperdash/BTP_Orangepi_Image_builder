from typing import Optional, List

from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository


class TechniqueParametersRepositoryInMemory(TechniqueParametersRepository):
    def __init__(self, some_parameters: List[TechniqueParameters] = None):
        self.technique_parameters = {}
        if some_parameters is not None:
            [self.save(parameters) for parameters in some_parameters]

    def search_by_id(self, technique_id: TechniqueId) -> Optional[TechniqueParameters]:
        return self.technique_parameters.get(technique_id.contents.__str__())

    def save(self, technique_parameters: TechniqueParameters) -> None:
        self.technique_parameters[technique_parameters.technique_id.contents.__str__()] = technique_parameters
