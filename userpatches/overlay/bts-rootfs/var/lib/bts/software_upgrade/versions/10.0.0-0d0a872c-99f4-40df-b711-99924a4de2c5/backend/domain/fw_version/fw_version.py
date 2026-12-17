from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class FWVersion:
    version: str
    created_at: Optional[datetime] = field(default=None)
