from injector import inject
from polypie import polymorphic

from domain.device.operations.recent_techniques.recent_techniques import RecentTechniques
from domain.device.operations.recent_techniques.recent_techniques_repository import RecentTechniquesRepository
from domain.device.operations.recent_techniques.recent_techniques_updated import RecentTechniquesUpdated
from domain.device.read.technique.concentration.technique.technique_definition.technique_deleted import \
    TechniqueDefinitionDeleted
from domain.device.read.technique.concentration.technique.technique_started import TechniqueStarted


class RecentTechniquesUpdater:
    @inject
    def __init__(self, repository: RecentTechniquesRepository):
        self.repository = repository

    @polymorphic
    def handle(self, event: TechniqueStarted):
        recent_techniques = [event.technique_id,
                             *list(filter(lambda x: x != event.technique_id,
                                          self.repository.get().recent_techniques_list))][:10]
        self.repository.save(RecentTechniques(recent_techniques))
        return [RecentTechniquesUpdated(recent_techniques=recent_techniques)]

    @polymorphic
    def handle(self, event: TechniqueDefinitionDeleted):
        recent_techniques = list(filter(lambda x: x != event.technique_id, self.repository.get().recent_techniques_list))
        self.repository.save(RecentTechniques(recent_techniques))
        return [RecentTechniquesUpdated(recent_techniques=recent_techniques)]
