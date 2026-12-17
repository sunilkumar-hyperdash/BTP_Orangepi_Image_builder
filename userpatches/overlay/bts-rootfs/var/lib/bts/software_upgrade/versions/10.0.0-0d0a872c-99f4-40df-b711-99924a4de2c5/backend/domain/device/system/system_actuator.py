from typing import List, Tuple

from injector import inject
from polypie import polymorphic

from adapter.internal.device.client.device_client import DeviceClient
from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH
from common.cqrs.actuators.actuator import Actuator
from common.cqrs.effects import Effect
from domain.device.system.eject_usb import EjectUsb
from domain.device.system.eject_usb_failed import EjectUsbFailed
from domain.device.system.file_system.copy_file import CopyFile
from domain.device.system.file_system.copy_file_failed import CopyFileFailed
from domain.device.system.file_system.delete_file import DeleteFile
from domain.device.system.file_system.delete_file_failed import DeleteFileFailed
from domain.device.system.file_system.eject_path import EjectPath
from domain.device.system.file_system.eject_path_failed import EjectPathFailed
from domain.device.system.file_system.file_copied import FileCopied
from domain.device.system.file_system.file_deleted import FileDeleted
from domain.device.system.file_system.file_system import FileSystem
from domain.device.system.file_system.file_written import FileWritten
from domain.device.system.file_system.file_zipped import FileZipped
from domain.device.system.file_system.files_zipped import FilesZipped
from domain.device.system.file_system.filesystem_sync_failed import FilesystemSyncFailed
from domain.device.system.file_system.filesystem_synced import FilesystemSynced
from domain.device.system.file_system.path_ejected import PathEjected
from domain.device.system.file_system.read_file import ReadFile, ReadFileFailed, FileRead
from domain.device.system.file_system.sync_filesystem import SyncFilesystem
from domain.device.system.file_system.write_file import WriteFile
from domain.device.system.file_system.write_file_failed import WriteFileFailed
from domain.device.system.file_system.zip_file import ZipFile
from domain.device.system.file_system.zip_file_failed import ZipFileFailed
from domain.device.system.file_system.zip_files import ZipFiles
from domain.device.system.file_system.zip_files_failed import ZipFilesFailed
from domain.device.system.reboot import Reboot
from domain.device.system.shutdown import Shutdown
from domain.device.system.shutdown_system import ShutdownSystem
from domain.device.system.system import System
from domain.device.system.usb_ejected import UsbEjected


class SystemActuator(Actuator):
    @inject
    def __init__(self, system: System, file_system: FileSystem, device_client: DeviceClient):
        self.__device_client = device_client
        self.__system = system
        self.__file_system = file_system

    @polymorphic
    def execute(self, effect: WriteFile) -> Tuple[None, List[Effect]]:
        try:
            self.__file_system.write(effect.path, effect.content)
            return None, [FileWritten(effect.operation_id)]
        except Exception as err:
            return None, [WriteFileFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: ReadFile) -> Tuple[None, List[Effect]]:
        try:
            content = self.__file_system.read(effect.path)
            return None, [FileRead(operation_id=effect.operation_id, content=content, path=effect.path)]
        except Exception as err:
            return None, [ReadFileFailed(effect.operation_id, path=effect.path, error_message=str(err))]

    @polymorphic
    def execute(self, effect: ZipFile) -> Tuple[None, List[Effect]]:
        try:
            self.__file_system.zip_into(effect.file_path, effect.zipped_path)
            return None, [FileZipped(effect.operation_id)]
        except Exception as err:
            return None, [ZipFileFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: ZipFiles) -> Tuple[None, List[Effect]]:
        try:
            self.__file_system.zip_files_into(effect.file_paths, effect.zipped_path)
            return None, [FilesZipped(effect.operation_id)]
        except Exception as err:
            return None, [ZipFilesFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: DeleteFile) -> Tuple[None, List[Effect]]:
        try:
            self.__file_system.delete(effect.path)
            return None, [FileDeleted(effect.operation_id)]
        except Exception as err:
            return None, [DeleteFileFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: SyncFilesystem) -> Tuple[None, List[Effect]]:
        try:
            self.__system.sync_filesystem()
            return None, [FilesystemSynced(effect.operation_id)]
        except Exception as err:
            return None, [FilesystemSyncFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: CopyFile) -> Tuple[None, List[Effect]]:
        try:
            self.__file_system.copy(effect.path_from, effect.path_to)
            return None, [FileCopied(effect.operation_id)]
        except Exception as err:
            return None, [CopyFileFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: EjectUsb) -> Tuple[None, List[Effect]]:
        try:
            self.__system.eject_path(BASE_USB_DRIVE_PATH)
            return None, [UsbEjected(effect.operation_id)]
        except Exception as err:
            return None, [EjectUsbFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, effect: EjectPath) -> Tuple[None, List[Effect]]:
        try:
            self.__system.eject_path(effect.path)
            return None, [PathEjected(effect.operation_id, path=effect.path)]
        except Exception as err:
            return None, [EjectPathFailed(effect.operation_id, error_message=str(err))]

    @polymorphic
    def execute(self, _: Shutdown):
        self.__device_client.halt()
        self.__system.halt()
        return None, []

    @polymorphic
    def execute(self, _: ShutdownSystem):
        self.__system.halt()
        return None, []

    @polymorphic
    def execute(self, _: Reboot):
        self.__device_client.halt()
        self.__system.reboot()
        return None, []
