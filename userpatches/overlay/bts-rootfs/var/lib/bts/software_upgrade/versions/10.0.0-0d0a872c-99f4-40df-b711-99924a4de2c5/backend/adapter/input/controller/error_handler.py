import traceback

from flask import request

from adapter.input.controller.custom_exception import CustomException
from adapter.output.logging.logger import get_logger
from common.cqrs.error.application_error_handler import publish_application_error
from common.cqrs.event_bus.domain.event_bus import EventBus

logger = get_logger(__name__)
from typing import Union

def handle_internal_error(error: Union[Exception, CustomException], event_bus: EventBus, http_status_code: int = 500):
    logger.error(f"An exception occurred: {error}")
    status_code = http_status_code
    response_body = """{"application_error": {"status_code": %d ,"message": "%s"}}""" % (status_code, error.__str__())
    logger_message = f"An exception occurred processing {request.url}: {error}\n{traceback.format_exc()}"
    publish_application_error(logger_message, error, event_bus)

    return response_body, status_code


def handle_internal_error_by_logging(error: Union[Exception, CustomException], event_bus: EventBus, http_status_code: int = 500):
    logger.error(f"An exception occurred processing {request.url}: {error}\n{traceback.format_exc()}")
    response_body = """{"application_error": {"status_code": %d ,"message": "%s"}}""" % (
        http_status_code, error.__str__())
    return response_body, http_status_code
