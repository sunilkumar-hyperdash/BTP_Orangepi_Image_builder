from dataclasses import dataclass

from common.cqrs.effects import Query
from domain.application.context_error_reporting.contexts import ApplicationContext
from domain.operation_id import OperationId


@dataclass(frozen=True)
class GetApplicationContextErrorReport(Query):
    operation_id: OperationId
    context: ApplicationContext
