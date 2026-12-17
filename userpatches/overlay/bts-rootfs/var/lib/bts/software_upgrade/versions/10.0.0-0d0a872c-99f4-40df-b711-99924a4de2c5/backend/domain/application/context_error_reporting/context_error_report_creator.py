from injector import inject

from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.event_bus.domain.projection import Projection
from domain.application.context_error_reporting.context_error_report import ContextErrorReport
from domain.application.context_error_reporting.context_error_report_created import ContextErrorReportCreated
from domain.application.context_error_reporting.context_error_report_repository import ContextErrorReportRepository
from domain.application.context_error_reporting.contexts import ApplicationContext
from domain.application.context_error_reporting.error_in_context_occurred import ErrorInContextOccurred


class ContextErrorReportCreator(Projection):
    @inject
    def __init__(self, repository: ContextErrorReportRepository):
        self.__repository = repository

    def handle(self, event: ErrorInContextOccurred):
        self.__repository.save(ContextErrorReport(context=event.context,
                                                  state=event.state,
                                                  environment=event.environment,
                                                  error=event.error))
        if event.context == ApplicationContext.BTSFrontend:
            application_error_effects = [ApplicationErrorOccurred(
                code=ApplicationErrorCodes.FRONTEND_APPLICATION_ERROR,
                message=event.error)]
        else:
            application_error_effects = []
        return None, [ContextErrorReportCreated(event.operation_id)] + application_error_effects
