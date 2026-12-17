from typing import Dict

from injector import inject

from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.cloud.internet_status.is_connected_to_internet_query import IsConnectedToInternetQuery
from domain.device.system.system import System


class IsConnectedToInternetQueryHandler(QueryHandler):
    @inject
    def __init__(self, system: System):
        self.system = system

    def execute(self, query: IsConnectedToInternetQuery) -> Dict:
        return {"is_connected_to_internet": self.system.is_connected_to_internet(),
                "operation_id": query.operation_id.serialize()}
