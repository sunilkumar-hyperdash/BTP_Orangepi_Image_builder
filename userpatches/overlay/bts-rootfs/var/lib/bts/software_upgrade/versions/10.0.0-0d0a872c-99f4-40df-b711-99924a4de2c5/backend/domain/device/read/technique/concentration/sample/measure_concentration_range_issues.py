from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


def concentration_outside_normal_range(concentration: Concentration, definition: TechniqueDefinition) -> bool:
    return definition.normal_maximum_value is not None and concentration.value > definition.normal_maximum_value or definition.normal_minimum_value is not None and definition.normal_minimum_value > concentration.value

def concentration_outside_measurability_range(concentration: Concentration, definition: TechniqueDefinition) -> bool:
    return definition.detection_limit is not None and definition.detection_limit > concentration.value or definition.linearity_limit is not None and concentration.value > definition.linearity_limit

# Pathological case
def concentration_outside_higher_range(concentration: Concentration, definition: TechniqueDefinition) -> bool:
    return definition.normal_maximum_value is not None and concentration.value > definition.normal_maximum_value * 1.2
