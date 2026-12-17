from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.information.device_information import DeviceInformation
from domain.device.information.get_device_oem_query import GetDeviceOemQuery

logger = get_logger(__name__)


class DeviceOemGetter(QueryHandler):
    @inject
    def __init__(self, device_information: DeviceInformation):
        self.device_information = device_information

    def execute(self, query: GetDeviceOemQuery) -> dict:
        return {'oem': self.device_information.oem_id}
