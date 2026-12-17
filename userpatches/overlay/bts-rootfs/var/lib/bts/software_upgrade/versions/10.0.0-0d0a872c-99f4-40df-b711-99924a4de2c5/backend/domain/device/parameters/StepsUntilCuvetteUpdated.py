from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.operation_id import OperationId


@dataclass(frozen=True)
class StepsUntilCuvetteUpdated(Event):
    steps_until_cuvette: int
    operation_id: OperationId
