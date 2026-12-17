from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class FilesystemSyncFailed(Event):
    operation_id: OperationId
    error_message: str
