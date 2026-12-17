from injector import inject

from adapter.internal.device.client import serial_commands
from adapter.output.ascustomdict import ascustomdict
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.status.device_status_repository import DeviceStatusRepository


class DeviceStatusGetter(QueryHandler):
    @inject
    def __init__(self, repository: DeviceStatusRepository):
        self.__repository = repository

    def execute(self, query):
        return {
            serial_commands.DEVICE_STATUS: ascustomdict(self.__repository.get())
        }
