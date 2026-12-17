from datetime import datetime, timedelta
from enum import Enum


class TimePeriodType(Enum):
    ONE_DAY = 'ONE_DAY'
    ONE_WEEK = 'ONE_WEEK'
    ONE_MONTH = 'ONE_MONTH'
    ONE_YEAR = 'ONE_YEAR'
    SIX_MONTHS = 'SIX_MONTHS'
    TWO_YEARS = 'TWO_YEARS'
    RANGE = 'RANGE'

    def serialize(self) -> str:
        return self.name


def get_datetime_for_time_period(from_date: datetime, time_period: TimePeriodType) -> datetime:
    # Returns a date initialized to midnight
    days_per_period = {
        TimePeriodType.ONE_DAY: 1,
        TimePeriodType.ONE_WEEK: 7,
        TimePeriodType.ONE_MONTH: 30,
        TimePeriodType.ONE_YEAR: 365,
        TimePeriodType.SIX_MONTHS: 182,
        TimePeriodType.TWO_YEARS: 730,
    }
    day = from_date - timedelta(days=days_per_period[time_period])
    return datetime(*day.timetuple()[:-4])
