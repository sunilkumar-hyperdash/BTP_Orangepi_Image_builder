from dataclasses import dataclass
from typing import List, Tuple, Union

from polypie import polymorphic

from common.cqrs.effects import Effect
from common.cqrs.sagas.state import evolve
from domain.cloud.cloud_request_failed import CloudRequestFailed
from domain.cloud.upload.request_upload_access import RequestUploadAccess, UploadAccessGranted
from domain.cloud.upload.upload_file import UploadFile, UploadFileFailed, FileUploaded
from domain.cloud.upload.upload_file_to_cloud import UploadFileToCloud, UploadFileToCloudFailed, FileUploadedToCloud
from domain.operation_id import OperationId


@dataclass(frozen=True)
class UploadFileToCloudSagaState:
    pass


@dataclass(frozen=True)
class UploadFileToCloudSagaStateInProgress:
    operation_id: OperationId
    source_path: str


@dataclass(frozen=True)
class FetchingUploadUrl(UploadFileToCloudSagaStateInProgress):
    pass


@dataclass(frozen=True)
class UploadingContent(UploadFileToCloudSagaStateInProgress):
    pass


class UploadFileToCloudSaga:

    @polymorphic
    def handle(self, state: UploadFileToCloudSagaState, effect: UploadFileToCloud) -> Tuple[
        Union[FetchingUploadUrl, UploadFileToCloudSagaState], List[Effect]]:
        if issubclass(type(state), UploadFileToCloudSagaStateInProgress):
            return state, []

        state = FetchingUploadUrl(operation_id=effect.operation_id, source_path=effect.source_path)
        return state, [RequestUploadAccess(
            operation_id=effect.operation_id,
            path=effect.path)]

    @polymorphic
    def handle(self, state: FetchingUploadUrl, effect: UploadAccessGranted) -> Tuple[UploadingContent, List[Effect]]:
        return evolve(state, UploadingContent), [UploadFile(
            operation_id=effect.operation_id,
            url=effect.upload_url,
            source_path=state.source_path)]

    @polymorphic
    def handle(self, _: UploadingContent, effect: FileUploaded) -> Tuple[UploadFileToCloudSagaState, List[Effect]]:
        return UploadFileToCloudSagaState(), [FileUploadedToCloud(effect.operation_id)]

    @polymorphic
    def handle(self, _: UploadFileToCloudSagaStateInProgress, effect: Union[CloudRequestFailed, UploadFileFailed]) \
            -> Tuple[UploadFileToCloudSagaState, List[Effect]]:
        return UploadFileToCloudSagaState(), \
               [UploadFileToCloudFailed(effect.operation_id, error_message=effect.error_message)]

    # This is needed for test cases where linked saga is tested an this saga which is the only client of that saga is
    # not in InProgress state
    @polymorphic
    def handle(self, state: UploadFileToCloudSagaState, _: Union[CloudRequestFailed, UploadFileFailed, UploadAccessGranted, FileUploaded]) \
            -> Tuple[UploadFileToCloudSagaState, List[Effect]]:
        return state, []
