from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.cloud.cloud_effects import CloudQuery
from domain.operation_id import OperationId


@dataclass(frozen=True)
class UploadAccessGranted(Event):
    operation_id: OperationId
    upload_url: str


@dataclass(frozen=True)
class RequestUploadAccess(CloudQuery[UploadAccessGranted]):
    operation_id: OperationId
    path: str
