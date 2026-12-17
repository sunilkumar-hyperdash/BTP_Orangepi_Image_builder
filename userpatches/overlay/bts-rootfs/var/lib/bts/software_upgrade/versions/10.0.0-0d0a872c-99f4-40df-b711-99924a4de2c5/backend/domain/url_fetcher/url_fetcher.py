import abc
from typing import Optional


class URLFetcher(abc.ABC):
    @abc.abstractmethod
    def download_file(self, url: str, pathname: str) -> bool:
        pass

    @abc.abstractmethod
    def fetch_data(self, url: str) -> Optional[str]:
        pass


class DownloadFileError(Exception):
    pass


class FetchDataError(Exception):
    pass
