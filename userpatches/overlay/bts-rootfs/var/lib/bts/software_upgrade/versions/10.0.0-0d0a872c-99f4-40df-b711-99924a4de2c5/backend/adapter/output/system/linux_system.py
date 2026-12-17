import os
import shlex
import socket
import subprocess
import time
from datetime import datetime
from typing import Optional

from adapter.output.logging.logger import get_logger
from domain.device.system.system import System

logger = get_logger(__name__)


class LinuxSystem(System):
    def set_date_time(self, now: datetime, tz: Optional[str] = None):
        if tz is not None:
            self.set_timezone(tz)
        time_string = now.strftime("%Y-%m-%d %H:%M:%S")
        logger.debug("timedatectl set-time '%s'" % time_string)
        subprocess.call(shlex.split("timedatectl set-time '%s'" % time_string))

    def set_timezone(self, tz: str):
        os.environ['TZ'] = tz
        time.tzset()
        logger.info(f'set-timezone {tz}')
        subprocess.call(shlex.split(f"timedatectl set-timezone {tz}"))

    def reboot(self):
        os.system("reboot")

    def halt(self):
        os.system("halt")

    def is_usb_mounted(self, path) -> bool:
        return os.path.ismount(path)

    def sync_filesystem(self):
        os.system("sync")

    def eject_path(self, path: str):
        path = path.rstrip("/")
        device = os.popen(
            f"mount | grep  {path} | grep dev | cut -d ' ' -f 1 | sed -e 's|/dev/||' -e s/[0-9]*//g").read().strip()
        if device:
            os.system(f"eject {device}")
        else:
            raise Exception(f"Could not find device for {path}")

    def is_connected_to_internet(self):
        timeout = 3
        host = "8.8.8.8"
        port = 53
        try:
            socket.setdefaulttimeout(timeout)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
            return True
        except socket.error as ex:
            return False
