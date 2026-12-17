from eventlet import sleep

from adapter.output.logging.logger import get_logger
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.event_scheduler.scheduled_events_queue import ScheduledEventsQueue
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock

logger = get_logger(__name__)


def event_scheduler_runner(scheduled_events: ScheduledEventsQueue, event_bus: EventBus, clock: MonotonicClock):
    logger.debug('Starting event_scheduler_runner')
    while True:
        try:
            now = clock.now()
            event = scheduled_events.expired(now)
            if event is None:
                sleep(0.01)
            else:
                logger.trace("%s: publishing event: %s", __name__, event)
                event_bus.publish([event])
        except Exception as e:
            logger.error(f'An error occurred {e}')
