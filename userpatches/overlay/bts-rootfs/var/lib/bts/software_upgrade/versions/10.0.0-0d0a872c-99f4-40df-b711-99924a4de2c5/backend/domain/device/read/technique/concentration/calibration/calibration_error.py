from enum import Enum


class CalibrationError(Enum):
    FACTOR_OUTSIDE_RANGE = 'FACTOR_OUTSIDE_RANGE'

    def serialize(self) -> str:
        return self.name
