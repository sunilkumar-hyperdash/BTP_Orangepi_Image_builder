from dataclasses import dataclass, field
from typing import Optional

from common.cqrs.effects import Event
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes


@dataclass(frozen=True)
class ApplicationErrorOccurred(Event):
    message: str
    code: ApplicationErrorCodes
    error_type: Optional[ApplicationErrorTypes] = field(default=None)
    effect: Optional[str] = field(default=None)
    handler: Optional[str] = field(default=None)
    state: Optional[str] = field(default=None)
    source: Optional[str] = field(default=None)
    list_value: Optional[list] = field(default=None)
    critical_error: Optional[bool] = field(default=False)
