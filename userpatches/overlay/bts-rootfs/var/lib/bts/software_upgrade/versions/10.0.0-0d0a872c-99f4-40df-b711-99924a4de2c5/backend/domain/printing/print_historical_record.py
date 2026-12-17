from dataclasses import dataclass


@dataclass(frozen=True)
class PrintHistoricalRecord:
    record_id: str
