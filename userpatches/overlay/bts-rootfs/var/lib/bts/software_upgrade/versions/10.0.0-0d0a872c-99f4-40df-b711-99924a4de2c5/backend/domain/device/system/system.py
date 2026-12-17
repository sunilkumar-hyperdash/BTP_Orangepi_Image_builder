import abc
import datetime

from typing import Optional


class System(abc.ABC):
    @abc.abstractmethod
    def halt(self):
        pass

    @abc.abstractmethod
    def reboot(self):
        pass

    @abc.abstractmethod
    def set_date_time(self, now: datetime, tz: Optional[str] = None):
        pass

    @abc.abstractmethod
    def is_usb_mounted(self, path: str) -> bool:
        pass

    @abc.abstractmethod
    def sync_filesystem(self):
        pass

    @abc.abstractmethod
    def eject_path(self, path: str):
        pass

    @abc.abstractmethod
    def is_connected_to_internet(self):
        pass
