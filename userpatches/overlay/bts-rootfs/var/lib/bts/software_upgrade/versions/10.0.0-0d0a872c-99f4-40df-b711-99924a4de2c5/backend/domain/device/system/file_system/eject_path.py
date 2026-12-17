from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.operation_id import OperationId


@dataclass(frozen=True)
class EjectPath(Command):
    operation_id: OperationId
    path: str
