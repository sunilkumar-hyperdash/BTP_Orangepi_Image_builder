from dataclasses import dataclass, field
from typing import Any, Optional

from eventlet.queue import PriorityQueue

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Event
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock

logger = get_logger(__name__)


@dataclass(order=True)
class PrioritizedItem:
    timestamp: float
    item: Any = field(compare=False)
    key: Optional[str] = field(compare=False, default=None)


class ScheduledEventsQueue:
    def __init__(self, clock: MonotonicClock):
        self.clock = clock
        self.scheduled_events: PriorityQueue = PriorityQueue()

    def schedule(self, seconds_later: int, event: Event, key: str = None):
        self.scheduled_events.put(PrioritizedItem(timestamp=int(self.clock.now(seconds_later)),
                                                  item=event,
                                                  key=key))

    def _peek(self) -> Optional[PrioritizedItem]:
        if not self.empty():
            return self.scheduled_events.queue[0]
        else:
            return None

    def first(self) -> Event:
        return self.scheduled_events.get().item

    def empty(self) -> bool:
        return self.scheduled_events.empty()

    def expired(self, now: float) -> Optional[Event]:
        if not self.empty():
            event = self.first() if self._peek().timestamp <= now else None
            if event is not None:
                self.scheduled_events.task_done()
            return event
        else:
            return None

    def remove(self, key: str):
        self.scheduled_events.queue = list(
            filter(lambda scheduled_event: scheduled_event.key != key, self.scheduled_events.queue))
