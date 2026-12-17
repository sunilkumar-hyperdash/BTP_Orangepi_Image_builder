from adapter.output.logging.logger import get_logger
from adapter.input.controller.custom_exception import CustomException
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes
from common.cqrs.error.application_errror_response import ApplicationErrorResponse
from common.cqrs.event_bus.domain.event_bus import EventBus
from typing import Union, TypeVar

logger = get_logger(__name__)
T = TypeVar('T')


def add_application_error_effect(logger_message, err: Union[Exception, CustomException], command, effects,
                                 service_type):
    logger.error(logger_message)
    return effects + [__get_application_error_occurred(err, command, service_type)]


def publish_application_error(logger_message, err: Union[Exception, CustomException], event_bus: EventBus):
    logger.error(logger_message)
    event_bus.publish([__get_application_error_occurred(err)])


def is_communication_lost_with_photometer_error(error: CustomException) -> bool:
    return error.error_type == ApplicationErrorTypes.COMMUNICATIONS and \
        error.code == ApplicationErrorCodes.COMMUNICATION_LOST_WITH_PHOTOMETER.value


def __get_application_error_occurred(err: Union[Exception, CustomException], command: T = None, service_type: T = None,
                                     state=None):
    exception_info = __mapping_custom_exception_to_event(err)
    handler = service_type.__name__ if service_type is not None else None
    command = command if command is not None else None
    return ApplicationErrorOccurred(message=err.__str__(),
                                    code=exception_info.code,
                                    source=exception_info.source,
                                    error_type=exception_info.error_type,
                                    effect=command,
                                    list_value=exception_info.list_value,
                                    critical_error=exception_info.critical_error,
                                    handler=handler,
                                    state=state
                                    )


def __mapping_custom_exception_to_event(error: Union[Exception, CustomException]) -> ApplicationErrorResponse:
    code = error.code if hasattr(error, 'code') else ApplicationErrorCodes.INTERNAL_ERROR
    source = error.source if hasattr(error, 'source') else None
    error_type = error.error_type if hasattr(error, 'error_type') else ApplicationErrorTypes.NOT_DEFINED
    list_value = error.list_value if hasattr(error, 'list_value') else None
    critical_error = error.critical_error if hasattr(error, 'critical_error') else False
    message = error.__str__()

    return ApplicationErrorResponse(message=message,
                                    code=code,
                                    source=source,
                                    error_type=error_type,
                                    list_value=list_value,
                                    critical_error=critical_error
                                    )
