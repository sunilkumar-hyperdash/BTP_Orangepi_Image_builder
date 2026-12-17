from typing import Optional

from adapter.input.url_fetcher.curl_url_fetcher import CurlURLFetcher
from adapter.input.url_fetcher.usb_drive_fetcher import UsbDriveURLFetcher
from domain.url_fetcher.url_fetcher import URLFetcher


class RealURLFetcher(URLFetcher):
    def __init__(self):
        self.curl_fetcher = CurlURLFetcher()
        self.usb_drive_fetcher = UsbDriveURLFetcher()

    def fetch_data(self, url: str) -> Optional[str]:
        if self.curl_fetcher.internet_on():
            return self.curl_fetcher.fetch_data(url)
        elif self.usb_drive_fetcher.usb_drive_on():
            return self.usb_drive_fetcher.fetch_data(url)
        else:
            return "[]"

    def download_file(self, url: str, pathname: str) -> bool:
        if self.curl_fetcher.internet_on():
            return self.curl_fetcher.download_file(url, pathname)
        elif self.usb_drive_fetcher.usb_drive_on():
            return self.usb_drive_fetcher.download_file(url, pathname)
        else:
            return False
