from dataclasses import dataclass, field
from datetime import datetime

from common.cqrs.effects import Query
from common.time.period import TimePeriodType
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


@dataclass(frozen=True)
class GetQualityControlMeasuresQuery(Query):
    technique_id: TechniqueId
    end_date: datetime = field(default_factory=lambda: datetime.today())
    time_period: TimePeriodType = TimePeriodType.ONE_YEAR


@dataclass(frozen=True)
class GetLastNQualityControlMeasuresQuery(Query):
    technique_id: TechniqueId
    limit: int = 30
