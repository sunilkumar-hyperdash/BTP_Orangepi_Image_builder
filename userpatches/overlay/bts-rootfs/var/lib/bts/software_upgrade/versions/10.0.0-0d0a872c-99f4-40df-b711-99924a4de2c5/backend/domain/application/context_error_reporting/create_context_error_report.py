from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class CreateContextErrorReport(Command):
    operation_id: OperationId
    context: str
    state: dict
    error: str
    environment: dict
