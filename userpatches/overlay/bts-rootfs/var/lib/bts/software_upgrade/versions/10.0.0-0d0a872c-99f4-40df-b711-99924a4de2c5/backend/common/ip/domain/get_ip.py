import abc

from typing import List


class GetIP(abc.ABC):
    @abc.abstractmethod
    def execute(self) -> List[str]:
        pass
