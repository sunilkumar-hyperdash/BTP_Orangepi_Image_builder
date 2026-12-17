from typing import List, Dict

from domain.application.context_error_reporting.context_error_report import ContextErrorReport
from domain.application.context_error_reporting.context_error_report_repository import ContextErrorReportRepository
from domain.application.context_error_reporting.contexts import ApplicationContext


class ContextErrorReportRepositoryInMemory(ContextErrorReportRepository):
    def __init__(self):
        self.reports = {}

    def save(self, report: ContextErrorReport) -> None:
        self.reports[report.context] = self.reports.get(report.context, []) + [report]

    def by_context_id(self, context: ApplicationContext) -> List[ContextErrorReport]:
        return self.reports.get(context, [])

    def all(self) -> Dict[str, List[ContextErrorReport]]:
        return self.reports
