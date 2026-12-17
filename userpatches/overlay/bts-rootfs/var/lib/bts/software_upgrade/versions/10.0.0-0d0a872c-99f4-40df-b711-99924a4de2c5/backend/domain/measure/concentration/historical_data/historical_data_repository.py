import abc
from datetime import datetime
from typing import List, Optional, Dict

from common.repositories.order_by import OrderBy
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord


class HistoricalDataRepository(abc.ABC):
    @abc.abstractmethod
    def search_by_period(self, from_date: datetime, to_date: datetime) -> List[Dict]:
        pass

    @abc.abstractmethod
    def by_record_id(self, record_id: str) -> Dict:
        pass

    @abc.abstractmethod
    def by_sample_id(self, sample_id: SampleId) -> List[Dict]:
        pass

    def search_by_extended_criteria(self,
                                    technique_id: Optional[List[TechniqueId]] = None,
                                    reading_type: Optional[List[ReadingType]] = None,
                                    sample_id: Optional[SampleId] = None,
                                    from_date: Optional[datetime] = None,
                                    to_date: Optional[datetime] = None,
                                    date_order_by: Optional[OrderBy] = OrderBy.ASC) -> List[Dict]:
        pass

    @abc.abstractmethod
    def save(self, measure: HistoricalRecord) -> None:
        pass

    @abc.abstractmethod
    def delete(self, until: datetime) -> None:
        pass

    @abc.abstractmethod
    def delete_by_id(self, record_id: str) -> None:
        pass
