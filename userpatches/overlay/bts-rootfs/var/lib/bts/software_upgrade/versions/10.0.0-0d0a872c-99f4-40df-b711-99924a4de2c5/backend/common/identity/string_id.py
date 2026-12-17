import abc
from dataclasses import dataclass


def is_strable(possible_id: any) -> bool:
    try:
        str(possible_id)
    except:
        return False
    return True


@dataclass(frozen=True)
class StringId(abc.ABC):
    contents: str

    def __post_init__(self):
        if type(self.contents) is not str:
            raise Exception(f'Non string provided to string id: {self.contents}')

    def serialize(self) -> str:
        return self.contents
