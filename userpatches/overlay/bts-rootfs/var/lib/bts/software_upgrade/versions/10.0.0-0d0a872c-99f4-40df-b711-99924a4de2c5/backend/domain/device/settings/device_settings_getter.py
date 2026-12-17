from typing import Dict, Union

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from common.time.clock.domain.clock import Clock
from domain.device.settings.get_device_settings import GetDeviceSettingsQuery
from domain.device.settings.device_settings import DeviceSettings
from domain.device.settings.settings_repository import DeviceSettingsRepository

logger = get_logger(__name__)


class DeviceSettingsGetter(QueryHandler):
    @inject
    def __init__(self, repository: DeviceSettingsRepository, clock: Clock):
        self.clock = clock
        self.repository = repository

    def execute(self, query: GetDeviceSettingsQuery) -> Dict[str, Union[DeviceSettings, str]]:
        return {'device_settings': ascustomdict(self.repository.get()),
                'date_time': self.clock.now().isoformat()}
