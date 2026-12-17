from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.application.context_error_reporting.context_error_report_repository import ContextErrorReportRepository
from domain.application.context_error_reporting.get_application_context_error_report import \
    GetApplicationContextErrorReport
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.application.context_error_reporting.context_error_report_repository import ContextErrorReportRepository
from domain.application.context_error_reporting.get_application_context_error_report import \
    GetApplicationContextErrorReport


class ApplicationContextErrorReportGetter(QueryHandler):
    @inject
    def __init__(self, repository: ContextErrorReportRepository):
        self.__repository = repository

    def execute(self, query: GetApplicationContextErrorReport):
        report = self.__repository.by_context_id(query.context)
        return {
            "reports": ascustomdict(report),
            "context": query.context.value,
            "operation_id": query.operation_id.serialize()
        }
