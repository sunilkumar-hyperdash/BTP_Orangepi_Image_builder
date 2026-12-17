from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class CopyFile(Command):
    operation_id: OperationId
    path_from: str
    path_to: str
