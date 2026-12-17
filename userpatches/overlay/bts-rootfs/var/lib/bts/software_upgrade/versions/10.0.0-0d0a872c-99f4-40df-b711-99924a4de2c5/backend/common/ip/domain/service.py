from typing import List, Dict

from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from common.ip.domain.query import ReadIpAddressQuery
from common.ip.infrastructure.real_get_ip import RealGetIP

logger = get_logger(__name__)


class IpAddressReader(QueryHandler):
    @inject
    def __init__(self, client: RealGetIP):
        self.client = client

    def execute(self, query: ReadIpAddressQuery) -> Dict[str, List[str]]:
        return {'addresses': self.client.execute()}
