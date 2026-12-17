from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.application.context_error_reporting.contexts import ApplicationContext
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ErrorInContextOccurred(Event):
    operation_id: OperationId
    context: ApplicationContext
    state: dict
    error: str
    environment: dict
