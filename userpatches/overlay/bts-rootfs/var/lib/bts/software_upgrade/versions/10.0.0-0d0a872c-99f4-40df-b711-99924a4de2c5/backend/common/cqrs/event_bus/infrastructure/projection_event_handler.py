import traceback
from typing import Iterable, Type

from injector import Injector

from adapter.output.logging.logger import get_logger
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.event_bus.domain.event_bus import EventBus

logger = get_logger(__name__)


def build_projection_event_handler(injector: Injector, event_type: Type, service_type: Type,
                                   projection_repository: Type = None):
    def event_handler(event: event_type):
        events = []
        entities = None
        service = injector.get(service_type)
        logger.trace("handling event %s to %s", type(event), type(service))
        try:
            result = service.handle(event)
            if result is not None and (not isinstance(result, Iterable) or len(result) == 1):
                entities = result
            elif result is not None and len(result) == 2:
                entities, events = result
            elif result is not None:
                raise RuntimeError('Wrong number of return values')

        except Exception as err:
            logger.error(f"An exception occurred: {err} while processing '{event}'\n {traceback.format_exc()}")
            code = err.code if hasattr(err, 'code') else ApplicationErrorCodes.INTERNAL_ERROR
            events += [ApplicationErrorOccurred(message=err.__str__(),
                                                code=code,
                                                effect=event,
                                                handler=service_type.__name__,
                                                state=None)]
        if projection_repository and entities is not None:
            repository = injector.get(projection_repository)
            if not isinstance(entities, Iterable):
                entities = [entities]
            for entity in entities:
                logger.debug(f'Saving {entity} to {type(repository)}')
                repository.save(entity)
        if events is not None and len(events) > 0:
            event_bus = injector.get(EventBus)
            event_bus.publish(events)

    return {'effect_type': event_type, 'callback': event_handler}
