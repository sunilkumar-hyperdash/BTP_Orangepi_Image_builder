from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ZipFile(Command):
    operation_id: OperationId
    file_path: str
    zipped_path: str
