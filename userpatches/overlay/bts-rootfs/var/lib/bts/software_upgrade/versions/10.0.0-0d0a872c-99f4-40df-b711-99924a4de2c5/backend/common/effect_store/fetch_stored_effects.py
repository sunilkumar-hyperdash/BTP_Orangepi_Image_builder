from dataclasses import dataclass

from domain.operation_id import OperationId


@dataclass(frozen=True)
class GetStoredEffects:
    operation_id: OperationId
