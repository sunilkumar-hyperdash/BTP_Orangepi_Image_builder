from common.repositories.order_by import OrderBy
from common.time.period import TimePeriodType, get_datetime_for_time_period
from domain.measure.concentration.historical_data.historical_data_filters import HistoricalDataFilters
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository


def do_query(repository: HistoricalDataRepository, query: HistoricalDataFilters):
    if query.time_period == TimePeriodType.RANGE:
        from_date = query.start_date
        to_date = query.end_date
    else:
        from_date = get_datetime_for_time_period(query.end_date,
                                                 query.time_period) if query.end_date is not None else None
        to_date = query.end_date
    return repository.search_by_extended_criteria(sample_id=query.sample_id,
                                                  technique_id=query.technique_id,
                                                  reading_type=query.reading_type,
                                                  from_date=from_date,
                                                  to_date=to_date,
                                                  date_order_by=OrderBy.DESC)
