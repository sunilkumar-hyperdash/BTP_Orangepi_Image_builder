from dataclasses import dataclass

from common.cqrs.effects import Command, Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ImportBackup(Command):
    operation_id: OperationId
    backup_file_name: str


@dataclass(frozen=True)
class BackupImported(Event):
    operation_id: OperationId


@dataclass(frozen=True)
class BackupFailed(Event):
    operation_id: OperationId
    error_message: str
