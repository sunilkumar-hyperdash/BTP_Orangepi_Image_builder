from typing import Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.parameters.get_device_parameters import GetDeviceParametersQuery
from domain.device.parameters.parameters_repository import DeviceParametersRepository

logger = get_logger(__name__)


class DeviceParametersGetter(QueryHandler):
    @inject
    def __init__(self, repository: DeviceParametersRepository):
        self.repository = repository

    def execute(self, query: GetDeviceParametersQuery) -> Dict:
        return ascustomdict(self.repository.get())
