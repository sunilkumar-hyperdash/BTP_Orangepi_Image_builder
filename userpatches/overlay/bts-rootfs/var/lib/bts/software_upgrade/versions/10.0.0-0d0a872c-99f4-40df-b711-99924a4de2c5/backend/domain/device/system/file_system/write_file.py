from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class WriteFile(Command):
    operation_id: OperationId
    path: str
    content: str
