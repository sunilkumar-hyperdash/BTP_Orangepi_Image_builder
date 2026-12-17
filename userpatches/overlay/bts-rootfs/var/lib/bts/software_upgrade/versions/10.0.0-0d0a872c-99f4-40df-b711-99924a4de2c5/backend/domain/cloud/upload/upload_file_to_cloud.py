from dataclasses import dataclass

from common.cqrs.effects import Command, Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class UploadFileToCloud(Command):
    operation_id: OperationId
    path: str
    source_path: str


@dataclass(frozen=True)
class FileUploadedToCloud(Event):
    operation_id: OperationId


@dataclass(frozen=True)
class UploadFileToCloudFailed(Event):
    operation_id: OperationId
    error_message: str
