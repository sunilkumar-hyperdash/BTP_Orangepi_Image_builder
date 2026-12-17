from sqlite3 import Connection
from typing import Tuple, List

from injector import inject, Injector

from adapter.output.logging.logger import get_logger
from apps.api.config.photometer_config import PhotometerConfig
from apps.api.database import load_business_fixtures, truncate_all_business_tables
from common.cqrs.effects import Effect
from common.reset_to_factory_defaults.domain.reset_to_factory_defaults import ResetToFactoryDefaults
from common.reset_to_factory_defaults.domain.reseter_to_factory_defaults import ReseterToFactoryDefaults
from common.reset_to_factory_defaults.domain.system_reset_to_factory_defaults import SystemResetToFactoryDefaults
from domain.device.settings.settings_repository import DeviceSettingsRepository

logger = get_logger(__name__)


class RealReseterToFactoryDefaults(ReseterToFactoryDefaults):
    @inject
    def __init__(self, injector: Injector, config: PhotometerConfig, connection: Connection):
        self.connection = connection
        self.injector = injector
        self.config = config

    def execute(self, command: ResetToFactoryDefaults) -> Tuple[None, List[Effect]]:
        device_settings_repository = self.injector.get(DeviceSettingsRepository)
        device_settings_from_DB = device_settings_repository.get()

        truncate_all_business_tables(self.connection)
        load_business_fixtures(self.injector, device_settings_from_DB)

        return None, [SystemResetToFactoryDefaults()]
