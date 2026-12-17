import abc
import uuid
from dataclasses import dataclass, field


def is_uuidable(possible_uuid: any) -> bool:
    try:
        uuid.UUID(possible_uuid)
    except:
        return False
    return True


# This was done in order to increase the performance of the equals method in UuidableId
_IgnorableId = uuid.UUID('00000000-2081-4b31-90f9-85fbd7b6076f')


@dataclass(frozen=True)
class UuidableId(abc.ABC):
    contents: uuid = field(default_factory=uuid.uuid4)

    def __post_init__(self):
        if type(self.contents) is not uuid.UUID:
            if is_uuidable(self.contents):
                object.__setattr__(self, 'contents', uuid.UUID(self.contents))

        if type(self.contents) is not uuid.UUID:
            raise Exception(f'Non UUIDable value supplied to Uuuidable Id: {self.contents}')

    def serialize(self) -> str:
        return self.contents.__str__()

    def __eq__(self, other):
        try:
            return True \
                if self.contents == _IgnorableId or other.contents == _IgnorableId \
                else self.contents == other.contents
        except Exception:
            return False

    @staticmethod
    def ignorable():
        return UuidableId(_IgnorableId)
