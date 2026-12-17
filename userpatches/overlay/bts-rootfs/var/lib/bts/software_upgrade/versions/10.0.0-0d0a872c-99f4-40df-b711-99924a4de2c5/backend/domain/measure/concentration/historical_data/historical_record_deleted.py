from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class HistoricalRecordDeleted(Event):
    record_id: str
    operation_id: OperationId
    historical_record: dict
