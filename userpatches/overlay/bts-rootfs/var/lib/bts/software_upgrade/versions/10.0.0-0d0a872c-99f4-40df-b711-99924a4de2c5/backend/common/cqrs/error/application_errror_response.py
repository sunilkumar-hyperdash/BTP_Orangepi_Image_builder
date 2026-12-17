from dataclasses import dataclass, field
from typing import List

from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes


@dataclass(frozen=True)
class ApplicationErrorResponse:
    error_type: ApplicationErrorTypes
    code: ApplicationErrorCodes
    message: str
    source: str = ''
    list_value: List[str] = field(default_factory=list)
    critical_error: bool = False
