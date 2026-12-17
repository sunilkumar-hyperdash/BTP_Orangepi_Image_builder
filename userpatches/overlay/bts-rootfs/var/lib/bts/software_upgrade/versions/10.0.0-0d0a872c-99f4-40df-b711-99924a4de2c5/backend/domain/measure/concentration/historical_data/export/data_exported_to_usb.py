from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class DataExportedToUsb(Event):
    operation_id: OperationId
    file_name: str
