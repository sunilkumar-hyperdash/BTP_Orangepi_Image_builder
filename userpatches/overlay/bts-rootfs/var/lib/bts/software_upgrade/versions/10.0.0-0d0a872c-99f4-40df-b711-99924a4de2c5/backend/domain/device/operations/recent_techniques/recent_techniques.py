from dataclasses import dataclass, field
from typing import List, Optional

from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class RecentTechniques:
    recent_techniques_list: Optional[List[TechniqueId]] = field(default_factory=lambda: [])
