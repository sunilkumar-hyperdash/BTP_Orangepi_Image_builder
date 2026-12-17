from typing import Union

from common.time.clock.infrastructure.monotonic_clock import MonotonicClock
from domain.unit_types import Second, Millisecond


class FakeMonotonicClock(MonotonicClock):
    def __init__(self, current_time: Millisecond):
        self.__current_time_in_millis: Millisecond = current_time

    def now_in_millis(self, milliseconds_later: Millisecond = 0) -> Millisecond:
        return self.__current_time_in_millis + milliseconds_later

    def now(self, seconds_later: Union[int, Second] = 0) -> Second:
        return int(self.__current_time_in_millis / 1000) + seconds_later

    def to_the_future(self, seconds_later: Union[int, Second] = 0):
        # This is not mutable, move along
        self.__current_time_in_millis += (seconds_later * 1000)

    def set(self, time: Millisecond):
        # This is not mutable, move along
        self.__current_time_in_millis = time

    def set_from_seconds(self, time: Second):
        # This is not mutable, move along
        self.__current_time_in_millis = time * 1000

    @staticmethod
    def from_seconds(seconds: Second) -> "FakeMonotonicClock":
        return FakeMonotonicClock(int(seconds) * 1000)
