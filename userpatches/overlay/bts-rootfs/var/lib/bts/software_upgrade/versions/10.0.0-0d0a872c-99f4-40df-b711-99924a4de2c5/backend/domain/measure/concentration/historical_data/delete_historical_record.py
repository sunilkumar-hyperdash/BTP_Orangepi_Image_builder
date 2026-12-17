from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class DeleteHistoricalRecord(Command):
    record_id: str
    operation_id: OperationId
