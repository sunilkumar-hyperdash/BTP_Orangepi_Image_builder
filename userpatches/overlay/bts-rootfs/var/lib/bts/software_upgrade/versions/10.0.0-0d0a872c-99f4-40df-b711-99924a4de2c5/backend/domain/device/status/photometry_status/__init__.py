from enum import Enum


class PhotometryStatus(Enum):
    OK_STATUS = True
    NO_OK_STATUS = False

    def serialize(self) -> bool:
        return self.value
