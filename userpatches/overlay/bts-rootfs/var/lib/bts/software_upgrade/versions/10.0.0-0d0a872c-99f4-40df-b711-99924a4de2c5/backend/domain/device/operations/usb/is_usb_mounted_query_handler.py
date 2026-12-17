from typing import Dict

from injector import inject

from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.operations.usb.is_usb_mounted_query import IsUsbMountedQuery
from domain.device.system.system import System


class IsUsbMountedQueryHandler(QueryHandler):
    @inject
    def __init__(self, system: System):
        self.system = system

    def execute(self, query: IsUsbMountedQuery) -> Dict:
        return {'is_usb_mounted': self.system.is_usb_mounted(BASE_USB_DRIVE_PATH), 'operation_id': query.operation_id.serialize()}
