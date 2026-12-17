import logging
import os
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class PhotometerConfig:
    __instance = None
    repositories: str = field(default='in_memory')
    cloud_api_url: str = field(default='http://localhost:8100')
    database_url: str = field(default='file::memory:?check_same_thread=True')
    system: str = field(default='fake')
    debug: str = field(default='False')
    device_state_path: str = field(default='/var/lib/bts')
    device_type: str = field(default='fake')
    device_path: str = field(default='')
    enable_debug_logs: bool = field(default=False)
    environment: str = field(default='development')
    host: str = field(default='localhost')
    load_fixtures_development: bool = field(default=False)
    log_level: str = field(default="INFO")
    log_effects: bool = field(default=False)
    port: int = field(default=8080)
    printer_type: str = field(default='fake')
    printer_path: str = field(default='')
    software_upgrade_base_dir: str = field(default='/var/lib/bts/software_upgrade')
    software_upgrade_base_url: str = field(default='https://artifacts.btsplatform.net')
    upgrade_frontend_base_dir: str = field(default='')
    url_fetcher: str = field(default='fake')
    local_software_version_container: str = field(default='fake')
    reseter_to_factory_defaults: str = field(default='fake')
    is_running_tests: bool = field(default=False)

    @staticmethod
    def get_config():
        if PhotometerConfig.__instance is None:
            PhotometerConfig.__instance = PhotometerConfig(
                repositories=os.environ.get('REPOSITORIES', 'in_memory'),
                cloud_api_url=os.environ.get('CLOUD_API_URL', 'https://cloud-api.btsplatform.net/'),
                database_url=os.environ.get('DATABASE_URL',
                                            'file:safe_default_for_multithread_environments.db?check_same_thread=True'),
                system=os.environ.get('SYSTEM', 'fake'),
                debug=os.environ.get('DEBUG', 'False') == 'True',
                device_state_path=os.environ.get('DEVICE_STATE_PATH', '/var/lib/bts'),
                device_type=os.environ.get('DEVICE', 'fake'),
                printer_type=os.environ.get('PRINTER', 'fake'),
                enable_debug_logs=os.environ.get('ENABLE_DEBUG_LOGS', 'False') == 'True',
                environment=os.environ.get('ENV', 'development'),
                host=os.environ.get('LISTEN', '0.0.0.0'),
                load_fixtures_development=os.environ.get('LOAD_FIXTURES_DEVELOPMENT', 'False') == 'True',
                log_level=os.environ.get('LOG_LEVEL', 'INFO').upper(),
                log_effects=os.environ.get("LOG_EFFECTS", "False") == "True",
                port=os.environ.get('PORT', 8080),
                device_path=os.environ.get('SERIAL_PATH', '') if os.environ.get('DEVICE_PATH', '') == ''
                else os.environ.get('DEVICE_PATH', ''),
                printer_path=os.environ.get('PRINTER_PATH', ''),
                software_upgrade_base_dir=os.environ.get('SOFTWARE_UPGRADE_BASE_DIR', '/tmp/bts/software_upgrade'),
                software_upgrade_base_url=os.environ.get('SOFTWARE_UPGRADE_BASE_URL',
                                                         'https://artifacts.btsplatform.net'),
                upgrade_frontend_base_dir=os.environ.get('FRONTEND_DEPLOY_PATH', '/var/www/html'),
                url_fetcher=os.environ.get('URL_FETCHER', 'fake'),
                local_software_version_container=os.environ.get('LOCAL_SOFTWARE_VERSION_CONTAINER', 'fake'),
                reseter_to_factory_defaults=os.environ.get('RESETER_TO_FACTORY_DEFAULTS', 'fake'),
            )
            logger.warning(f'Using {PhotometerConfig.__instance}')
        return PhotometerConfig.__instance

    def in_memory_repositories(self):
        return self.repositories == "in_memory"

    def sql_repositories(self):
        return self.repositories == "sql"

    def fake_system(self):
        return self.system == "fake"

    def fake_url_fetcher(self):
        return self.url_fetcher == "fake"

    def fake_local_software_version_container(self):
        return self.local_software_version_container == "fake"

    def fake_reseter_to_factory_defaults(self):
        return self.reseter_to_factory_defaults == "fake"

    def fake_printer_type(self):
        return self.printer_type == "fake"

    def fake_device_type(self):
        return self.device_type == "fake"


BASE_USB_DRIVE_PATH = "/mnt/usbdrive/"
