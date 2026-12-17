import abc

from domain.device.operations.recent_techniques.recent_techniques import RecentTechniques


class RecentTechniquesRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: RecentTechniques) -> None:
        pass

    @abc.abstractmethod
    def get(self) -> RecentTechniques:
        pass
