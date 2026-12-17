from typing import Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.operations.recent_techniques.get_recent_techniques import GetRecentTechniques
from domain.device.operations.recent_techniques.recent_techniques_repository import RecentTechniquesRepository


class RecentTechniquesGetter(QueryHandler):
    @inject
    def __init__(self, repository: RecentTechniquesRepository):
        self.repository = repository

    def execute(self, query: GetRecentTechniques) -> Dict:
        return ascustomdict(self.repository.get())
