from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ImportableBackups:
    name: str
    version: str
    date: datetime
