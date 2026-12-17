from dataclasses import dataclass

from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class GetTechniqueParametersQuery:
    technique_id: TechniqueId
