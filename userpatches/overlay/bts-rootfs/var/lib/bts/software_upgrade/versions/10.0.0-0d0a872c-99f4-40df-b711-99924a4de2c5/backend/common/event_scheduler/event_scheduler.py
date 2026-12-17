import polypie
from injector import inject

from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.event_scheduler.scheduled_events_queue import ScheduledEventsQueue
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock


class EventScheduler:
    @inject
    def __init__(self, scheduled_events_queue: ScheduledEventsQueue, clock: MonotonicClock):
        self.clock = clock
        self.scheduled_events_queue = scheduled_events_queue

    @polypie.polymorphic
    def execute(self, command: ScheduleEvent):
        if command.update_every is not None and command.update_event_type is not None:
            self.schedule_updates(command)
        self.scheduled_events_queue.schedule(seconds_later=command.seconds_later, event=command.event, key=command.key)
        return None, []

    @polypie.polymorphic
    def execute(self, command: CancelScheduledEvents):
        self.scheduled_events_queue.remove(command.key)
        return None, []

    def schedule_updates(self, command: ScheduleEvent):
        start = 0
        stop = command.seconds_later
        scheduling_times = range(start, stop, command.update_every)
        number_of_updates = len(scheduling_times)
        update_events = [(timeout, command.update_event_type(order=index, total=number_of_updates))
                         for index, timeout in enumerate(scheduling_times, 1)]
        [self.scheduled_events_queue.schedule(timeout, update, key=command.key) for timeout, update in update_events]
