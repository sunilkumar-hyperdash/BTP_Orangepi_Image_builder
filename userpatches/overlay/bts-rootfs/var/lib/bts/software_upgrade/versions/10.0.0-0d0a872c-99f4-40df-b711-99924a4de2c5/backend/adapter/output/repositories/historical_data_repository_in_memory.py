from datetime import datetime
from typing import List, Optional, Dict

from adapter.output.ascustomdict import ascustomdict
from common.repositories.order_by import OrderBy
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord


class HistoricalDataRepositoryInMemory(HistoricalDataRepository):
    def __init__(self, initial_historical_records: List[HistoricalRecord] = None):
        self.historical_records = []
        if initial_historical_records is not None:
            [self.save(record) for record in initial_historical_records]

    def by_record_id(self, record_id: str) -> Dict:
        result = list(filter(lambda saved_record: saved_record.id == record_id, self.historical_records))
        if result.__len__() != 1:
            raise ValueError(f'Can not find a historical record with id {record_id}')
        else:
            return ascustomdict(result[0])

    def search_by_period(self, from_date: datetime, to_date: datetime) -> List[Dict]:
        return [ascustomdict(record) for record in self.historical_records if
                from_date <= record.occurred_at <= to_date]

    def by_sample_id(self, sample_id: SampleId) -> List[Dict]:
        return [ascustomdict(record) for record in self.historical_records if sample_id == record.sample_id]

    def search_by_extended_criteria(self, technique_id: Optional[TechniqueId] = None,
                                    reading_type: Optional[ReadingType] = None,
                                    sample_id: Optional[SampleId] = None,
                                    from_date: Optional[datetime] = None,
                                    to_date: Optional[datetime] = None,
                                    date_order_by: Optional[OrderBy] = None) -> List[Dict]:
        return [ascustomdict(record) for record in self.historical_records
                if (technique_id is None or record.technique_id in technique_id)
                and (reading_type is None or record.reading_type in reading_type)
                and (sample_id is None or sample_id == record.sample_id)
                and (from_date is None or from_date <= record.occurred_at <= to_date)]

    def save(self, record: HistoricalRecord) -> None:
        self.historical_records = list(
            filter(lambda saved_record: saved_record.id != record.id, self.historical_records))
        self.historical_records += [record]

    def delete(self, until: datetime) -> None:
        self.historical_records = list(
            filter(lambda saved_record: saved_record.occurred_at > until, self.historical_records))

    def delete_by_id(self, record_id: str) -> None:
        self.by_record_id(record_id)
        self.historical_records = list(
            filter(lambda saved_record: saved_record.id != record_id, self.historical_records))
