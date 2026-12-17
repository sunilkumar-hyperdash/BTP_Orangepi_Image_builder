import json
from pathlib import Path

import requests

from apps.api.app.tools import to_javascript
from common.http.http_client import HttpClient
from common.http.http_response import HttpResponse


class RealHttpClient(HttpClient):
    def post(self, endpoint: str, body: dict) -> HttpResponse:
        response = requests.post(endpoint, data=json.dumps(to_javascript(body)), timeout=30)
        return HttpResponse(ok=response.ok, text=response.text)

    def upload(self, endpoint: str, from_path: str) -> HttpResponse:
        response = requests.put(endpoint, data=Path(from_path).read_bytes(), timeout=30)
        return HttpResponse(ok=response.ok, text=response.text)
