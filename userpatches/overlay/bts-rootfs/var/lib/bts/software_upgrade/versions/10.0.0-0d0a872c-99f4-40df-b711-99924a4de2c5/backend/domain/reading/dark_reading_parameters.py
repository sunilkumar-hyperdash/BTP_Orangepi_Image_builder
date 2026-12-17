from dataclasses import dataclass


@dataclass(frozen=True)
class DarkReadingParameters:
    integration_time: int
