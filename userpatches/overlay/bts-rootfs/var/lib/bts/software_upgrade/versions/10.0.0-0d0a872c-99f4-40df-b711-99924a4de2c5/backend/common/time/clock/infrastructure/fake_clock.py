import datetime

from common.time.clock.domain.clock import Clock


class FakeClock(Clock):
    def now(self, seconds_later: int = 0):
        return datetime.datetime.now() + datetime.timedelta(seconds=seconds_later)
