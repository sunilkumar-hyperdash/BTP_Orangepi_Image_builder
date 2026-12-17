from typing import List

from common.cqrs.error.application_error_codes import ApplicationErrorCodes


class CustomException(Exception):
    def __init__(self, message: str, error_type: TypeError, code: ApplicationErrorCodes, source: str,
                 list_value: List[str] = [], critical_error: bool = False):
        super().__init__(message)
        self.error_type = error_type
        self.code = code
        self.source = source
        self.list_value = list_value
        self.critical_error = critical_error
