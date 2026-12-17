from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List

from common.cqrs.effects import Query
from common.time.period import TimePeriodType
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.sum_placing.reading_type import ReadingType


@dataclass(frozen=True)
class GetHistoricalDataQuery(Query):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    reading_type: Optional[List[ReadingType]] = None
    sample_id: Optional[SampleId] = None
    technique_id: Optional[List[TechniqueId]] = None
    time_period: Optional[TimePeriodType] = None
