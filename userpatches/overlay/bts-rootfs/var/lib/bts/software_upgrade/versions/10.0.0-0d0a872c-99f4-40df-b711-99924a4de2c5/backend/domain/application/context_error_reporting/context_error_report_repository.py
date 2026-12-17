import abc
from typing import List, Dict

from domain.application.context_error_reporting.context_error_report import ContextErrorReport
from domain.application.context_error_reporting.contexts import ApplicationContext


class ContextErrorReportRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: ContextErrorReport) -> None:
        pass

    @abc.abstractmethod
    def by_context_id(self, context: ApplicationContext) -> List[ContextErrorReport]:
        pass

    @abc.abstractmethod
    def all(self) -> Dict[str, List[ContextErrorReport]]:
        pass
