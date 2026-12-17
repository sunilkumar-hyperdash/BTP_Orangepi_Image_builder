from dataclasses import dataclass


@dataclass(frozen=True)
class HttpResponse:
    ok: bool
    text: str
