from dataclasses import dataclass

from domain.operation_id import OperationId


@dataclass(frozen=True)
class UpdateStepsUntilCuvette:
    steps_until_cuvette: int
    operation_id: OperationId
