import time

from domain.unit_types import Millisecond


class MonotonicClock:
    def now(self, seconds_later: int = 0) -> float:
        return time.monotonic() + seconds_later

    def now_in_millis(self, milliseconds_later: Millisecond = 0) -> Millisecond:
        return int(time.monotonic_ns() / 1000000) + milliseconds_later
