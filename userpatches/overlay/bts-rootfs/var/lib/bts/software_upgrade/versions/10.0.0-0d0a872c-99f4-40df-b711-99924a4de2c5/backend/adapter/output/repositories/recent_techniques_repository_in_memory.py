from domain.device.operations.recent_techniques.recent_techniques import RecentTechniques
from domain.device.operations.recent_techniques.recent_techniques_repository import RecentTechniquesRepository


class RecentTechniquesRepositoryInMemory(RecentTechniquesRepository):
    def __init__(self, initial_recent_techniques: RecentTechniques = None):
        self.recent_techniques = initial_recent_techniques if initial_recent_techniques is not None else RecentTechniques()

    def save(self, recent_techniques: RecentTechniques) -> None:
        self.recent_techniques = recent_techniques

    def get(self) -> RecentTechniques:
        return self.recent_techniques
