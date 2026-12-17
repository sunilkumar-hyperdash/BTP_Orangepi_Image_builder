from dataclasses import dataclass

from common.cqrs.effects import Query
from domain.operation_id import OperationId


@dataclass(frozen=True)
class GetDeviceInformation(Query):
    operation_id: OperationId
