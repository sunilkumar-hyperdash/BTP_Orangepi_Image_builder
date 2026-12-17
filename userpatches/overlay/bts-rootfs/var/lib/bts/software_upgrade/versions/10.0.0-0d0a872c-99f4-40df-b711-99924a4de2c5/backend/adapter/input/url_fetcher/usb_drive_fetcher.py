import os
from shutil import copyfile
from typing import Optional

from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH
from domain.url_fetcher.url_fetcher import URLFetcher

VERSION_JSON_PATH = BASE_USB_DRIVE_PATH + "versions.json"


class UsbDriveURLFetcher(URLFetcher):
    def fetch_data(self, url: str) -> Optional[str]:
        with open(VERSION_JSON_PATH, "r") as file:
            return file.read()

    def download_file(self, url: str, pathname: str) -> bool:
        url_last_part = url.split("/")[-1]
        copyfile(BASE_USB_DRIVE_PATH + url_last_part, pathname)
        return True

    def usb_drive_on(self) -> bool:
        return os.path.exists(VERSION_JSON_PATH)
