from dataclasses import dataclass

from domain.application.context_error_reporting.contexts import ApplicationContext


@dataclass(frozen=True)
class ContextErrorReport:
    context: ApplicationContext
    error: str
    state: dict
    environment: dict
