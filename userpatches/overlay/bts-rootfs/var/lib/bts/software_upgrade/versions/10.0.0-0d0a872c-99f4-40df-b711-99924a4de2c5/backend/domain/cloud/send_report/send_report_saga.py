import json
from dataclasses import dataclass
from typing import List, Tuple, Union

from injector import inject
from polypie import polymorphic

from adapter.output.ascustomdict import ascustomdict
from apps.api.config.photometer_config import PhotometerConfig, BASE_USB_DRIVE_PATH
from common.cqrs.effects import Effect
from common.cqrs.sagas.end_saga import EndSaga
from common.cqrs.sagas.state import evolve
from common.effect_store.effect_store import EffectStore
from common.time.clock.domain.clock import Clock
from domain.application.states.current_internal_states_provider import CurrentInternalStatesProvider
from domain.cloud.send_report.case_id import CaseId
from domain.cloud.send_report.send_report import SendReport, SendReportFailed, ReportSent, SendReportProgressed, \
    SendReportTarget
from domain.cloud.upload.upload_file_to_cloud import UploadFileToCloud, UploadFileToCloudFailed, FileUploadedToCloud
from domain.device.information.device_information import DeviceInformation
from domain.device.system.file_system.copy_file import CopyFile
from domain.device.system.file_system.copy_file_failed import CopyFileFailed
from domain.device.system.file_system.eject_path import EjectPath
from domain.device.system.file_system.eject_path_failed import EjectPathFailed
from domain.device.system.file_system.file_copied import FileCopied
from domain.device.system.file_system.file_written import FileWritten
from domain.device.system.file_system.files_zipped import FilesZipped
from domain.device.system.file_system.path_ejected import PathEjected
from domain.device.system.file_system.write_file import WriteFile
from domain.device.system.file_system.write_file_failed import WriteFileFailed
from domain.device.system.file_system.zip_files import ZipFiles
from domain.device.system.file_system.zip_files_failed import ZipFilesFailed
from domain.operation_id import OperationId
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer


@dataclass(frozen=True)
class _DeviceReportExtraData:
    release_version: str
    serial_code: str
    device_id: str
    device_tag: str


@dataclass(frozen=True)
class SendReportSagaState:
    pass


@dataclass(frozen=True)
class SendReportSagaInProgressState(SendReportSagaState):
    operation_id: OperationId
    case_id: CaseId
    report_base_path: str
    target: SendReportTarget


@dataclass(frozen=True)
class WritingMetadata(SendReportSagaInProgressState):
    pass


@dataclass(frozen=True)
class WritingInternalStates(SendReportSagaInProgressState):
    pass


@dataclass(frozen=True)
class ZippingStates(SendReportSagaInProgressState):
    pass


@dataclass(frozen=True)
class SendingDeviceInformationToCloud(SendReportSagaInProgressState):
    pass


@dataclass(frozen=True)
class SendingReportArtifactToCloud(SendReportSagaInProgressState):
    pass


@dataclass(frozen=True)
class WritingToUSB(SendReportSagaInProgressState):
    pass


class SendReportSaga:
    @inject
    def __init__(self, config: PhotometerConfig,
                 effects: EffectStore,
                 current_internal_states_provider: CurrentInternalStatesProvider,
                 clock: Clock,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 device_information: DeviceInformation):
        self.__clock = clock
        self.__device_state_path = config.device_state_path
        self.__effects = effects
        self.__current_internal_states_provider = current_internal_states_provider
        self.__get_release_version = software_versions_container.get_current_version_id()
        self.__device_information = device_information

    Output = Tuple[Union[None, SendReportSagaState], List[Effect]]

    @polymorphic
    def handle(self, _: SendReportSagaState, effect: SendReport) -> Output:
        report_id = effect.case_id.serialize()
        state = WritingMetadata(
            operation_id=effect.operation_id,
            case_id=effect.case_id,
            target=effect.target,
            report_base_path=f"reports/bts/{report_id[:2]}/{report_id}")
        internal_states_as_json = json.dumps(self.__current_internal_states_provider.get_current_internal_state())
        write_file_operation_id = OperationId()
        return state, [
            SendReportProgressed(operation_id=state.operation_id, progress=40),
            WriteFile(
                operation_id=write_file_operation_id,
                path="/tmp/saga_states.json",
                content=internal_states_as_json)
        ]

    @polymorphic
    def handle(self, state: WritingMetadata, _: FileWritten) -> Output:
        metadata = _DeviceReportExtraData(
            release_version=self.__get_release_version,
            serial_code=self.__device_information.serial_code,
            device_id=self.__device_information.device_id.serialize(),
            device_tag=self.__device_information.device_tag)
        serialized_metadata = json.dumps(ascustomdict(metadata))

        return evolve(state, WritingInternalStates), [
            SendReportProgressed(operation_id=state.operation_id, progress=50),
            WriteFile(
                operation_id=OperationId(),
                path="/tmp/metadata.json",
                content=serialized_metadata
            )
        ]

    @polymorphic
    def handle(self, state: WritingInternalStates, _: FileWritten) -> Output:
        zip_files_operation_id = OperationId()
        return evolve(state, ZippingStates), [
            SendReportProgressed(operation_id=state.operation_id, progress=60),
            ZipFiles(operation_id=zip_files_operation_id,
                     file_paths=["/usr/local/bts/backend/logs/effects.log",
                                 "/tmp/saga_states.json",
                                 "/tmp/metadata.json",
                                 "/var/log/bts/backend/api.err.log",
                                 "/var/lib/bts/database/bts.db",
                                 "/var/lib/bts/device_information.json"],
                     zipped_path="/tmp/report.zip")
        ]

    @polymorphic
    def handle(self, state: ZippingStates, _: FilesZipped) -> Output:
        if state.target == SendReportTarget.CLOUD:
            send_file_operation_id = OperationId()
            return evolve(state, SendingDeviceInformationToCloud), [
                SendReportProgressed(operation_id=state.operation_id, progress=80),
                UploadFileToCloud(
                    operation_id=send_file_operation_id,
                    path=f"{state.report_base_path}/device_information.json",
                    source_path="/var/lib/bts/device_information.json")
            ]
        elif state.target == SendReportTarget.USB:
            send_file_operation_id = OperationId()
            return evolve(state, WritingToUSB), [
                SendReportProgressed(operation_id=state.operation_id, progress=80),
                CopyFile(
                    operation_id=send_file_operation_id,
                    path_from="/tmp/report.zip",
                    path_to=f"{BASE_USB_DRIVE_PATH}report_{self.__clock.now().strftime('%Y%m%d%H%M%S')}.zip")
            ]
        else:
            raise RuntimeError(f"Target not supported {state.target}")

    @polymorphic
    def handle(self, state: WritingToUSB, _: FileCopied) -> Output:
        return state, [EjectPath(operation_id=state.operation_id, path=BASE_USB_DRIVE_PATH)]

    @polymorphic
    def handle(self, state: SendingDeviceInformationToCloud, _: FileUploadedToCloud) -> Output:
        send_file_operation_id = OperationId()
        return evolve(state, SendingReportArtifactToCloud), [
            SendReportProgressed(operation_id=state.operation_id, progress=90),
            UploadFileToCloud(
                operation_id=send_file_operation_id,
                path=f"{state.report_base_path}/report.zip",
                source_path="/tmp/report.zip")
        ]

    @polymorphic
    def handle(self, state: SendingReportArtifactToCloud, _: FileUploadedToCloud) -> Output:
        return None, [ReportSent(state.operation_id), EndSaga()]

    @polymorphic
    def handle(self, state: WritingToUSB, _: PathEjected) -> Output:
        return None, [ReportSent(state.operation_id), EndSaga()]

    @polymorphic
    def handle(self, state: SendReportSagaInProgressState,
               effect: Union[
                   WriteFileFailed, UploadFileToCloudFailed, ZipFilesFailed, CopyFileFailed, EjectPathFailed]) \
            -> Output:
        return None, [SendReportFailed(state.operation_id, error_message=effect.error_message), EndSaga()]

    # This is needed for test cases where linked saga is tested and this saga which is the only client of that saga is
    # not in InProgress state
    @polymorphic
    def handle(self, __: SendReportSagaState, _: Union[
        FileUploadedToCloud,
        FileWritten,
        WriteFileFailed,
        UploadFileToCloudFailed,
        EjectPathFailed,
        PathEjected
    ]) -> Output:
        return None, []
