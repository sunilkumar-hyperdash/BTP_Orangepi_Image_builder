import abc
from datetime import datetime


class Clock(abc.ABC):
    @abc.abstractmethod
    def now(self, seconds_later: int = 0) -> datetime:
        pass
