from dataclasses import dataclass

from common.cqrs.effects import Command, Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class UploadFile(Command):
    operation_id: OperationId
    url: str
    source_path: str


@dataclass(frozen=True)
class FileUploaded(Event):
    operation_id: OperationId


@dataclass(frozen=True)
class UploadFileFailed(Event):
    operation_id: OperationId
    error_message: str
