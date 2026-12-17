import datetime
from typing import Optional

from adapter.output.logging.logger import get_logger
from domain.device.system.system import System

logger = get_logger(__name__)


class FakeSystem(System):
    last_command = ''
    is_mounted = False
    is_connected = False

    def sync_filesystem(self):
        logger.debug('sync filesystem requested')
        self.last_command = 'sync'

    def halt(self):
        logger.info('shutdown requested')
        self.last_command = 'shutdown'

    def reboot(self):
        logger.info('reboot requested')
        self.last_command = 'reboot'

    def set_date_time(self, now: datetime, tz: Optional[str] = None):
        logger.info(f'set datetime requested {now}')
        self.last_command = 'datetime'

    def is_usb_mounted(self, path: str) -> bool:
        logger.info(f'FAKE {path} {"is" if self.is_mounted else "is not"} mounted')
        return self.is_mounted

    def eject_path(self, path: str):
        logger.info(f'FAKE {path} ejected')
        self.is_mounted = False

    def is_connected_to_internet(self):
        logger.info(f"FAKE {'is' if self.is_connected else 'is not'} connected")
        return self.is_connected
