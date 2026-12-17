from dataclasses import dataclass, field

from domain.device.read.technique.concentration.technique.technique_definition.types import EnabledDisabledTypes


@dataclass(frozen=True)
class TechniqueDefinitionCarryover:
    carryover_movement: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    forward_steps_correction: int = field(default=0)
    backward_steps_correction: int = field(default=0)