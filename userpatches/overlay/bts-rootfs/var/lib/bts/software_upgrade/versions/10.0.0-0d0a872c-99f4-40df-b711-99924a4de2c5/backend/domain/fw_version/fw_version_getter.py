from injector import inject

from typing import Dict

from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.fw_version.fw_version_repository import \
    FWVersionRepository
from domain.fw_version.fw_version_query import GetFWVersionQuery


class FWVersionGetter(QueryHandler):

    firmware_version_key = 'firmware_version'

    @inject
    def __init__(self, repository: FWVersionRepository):
        self.repository = repository

    def execute(self, query: GetFWVersionQuery) -> Dict:
        last_record = self.repository.get_last_record()
        if last_record:
            return {
                self.firmware_version_key: last_record.version
            }
        return {}
