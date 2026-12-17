from dataclasses import dataclass

from common.cqrs.effects import Command, Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ReadFile(Command):
    operation_id: OperationId
    path: str


@dataclass(frozen=True)
class FileRead(Event):
    operation_id: OperationId
    path: str
    content: str


@dataclass(frozen=True)
class ReadFileFailed(Event):
    operation_id: OperationId
    path: str
    error_message: str
