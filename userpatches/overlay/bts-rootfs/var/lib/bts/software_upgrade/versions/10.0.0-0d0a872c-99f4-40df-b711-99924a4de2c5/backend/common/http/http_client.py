import abc
from abc import abstractmethod

from common.http.http_response import HttpResponse


class HttpClient(abc.ABC):

    @abstractmethod
    def post(self, endpoint: str, body: dict) -> HttpResponse:
        pass

    @abstractmethod
    def upload(self, endpoint: str, from_path: str) -> HttpResponse:
        pass
