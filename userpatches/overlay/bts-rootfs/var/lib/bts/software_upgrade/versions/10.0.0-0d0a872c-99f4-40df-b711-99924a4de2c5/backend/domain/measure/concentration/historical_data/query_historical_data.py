from typing import List, Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from domain.measure.concentration.historical_data.do_query import do_query
from domain.measure.concentration.historical_data.get_historical_data import GetHistoricalDataQuery
from domain.measure.concentration.historical_data.historical_data_filters import HistoricalDataFilters
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord


class HistoricalDataGetter:
    @inject
    def __init__(self, repository: HistoricalDataRepository):
        self.repository = repository

    def execute(self, query: GetHistoricalDataQuery) -> Dict[str, List[HistoricalRecord]]:
        filters = HistoricalDataFilters(**query.__dict__)
        result = {'historical_data': [ascustomdict(obj) for obj in do_query(self.repository, filters)]}
        return result
