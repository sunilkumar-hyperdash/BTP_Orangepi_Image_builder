from dataclasses import dataclass
from typing import Tuple, List

from injector import inject

from adapter.input.controller.custom_exception import CustomException
from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH, PhotometerConfig
from common.cqrs.command_bus.domain.command_handler import CommandHandler
from common.cqrs.effects import Command, Effect, Event
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.time.clock.domain.clock import Clock
from domain.device.system.file_system.file_system import FileSystem
from domain.device.system.system import System
from domain.operation_id import OperationId
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer


@dataclass(frozen=True)
class ExportBackup(Command):
    operation_id: OperationId


@dataclass(frozen=True)
class BackupExported(Event):
    operation_id: OperationId


class ExportBackupHandler(CommandHandler):

    @inject
    def __init__(self,
                 system: System,
                 file_system: FileSystem,
                 config: PhotometerConfig,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 clock: Clock) -> None:
        self.__system = system
        self.__file_system = file_system
        self.__config = config
        self.__software_versions_container = software_versions_container
        self.__clock = clock

    def execute(self, command: ExportBackup) -> Tuple[None, List[Effect]]:
        try:
            if not self.__system.is_usb_mounted(BASE_USB_DRIVE_PATH):
                custom_error = AppValidationMessages.utilities().usb_device_not_found()
                raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                      custom_error.source, custom_error.list_value)

            backup_file_name = self.__get_backup_file_name()
            database_file = self.__config.database_url.replace("file://", "").replace("file:", "")
            self.__file_system.copy(
                from_=database_file,
                to=backup_file_name)
            return None, [BackupExported(command.operation_id)]

        except Exception as err:
            custom_error = AppValidationMessages.utilities().export_backup_failed()
            message = f"{custom_error.message} {err}"
            raise CustomException(message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

    def __get_backup_file_name(self) -> str:
        release_version = self.__software_versions_container.get_current_version_id()
        return f"{BASE_USB_DRIVE_PATH}bts.{str(release_version)[0:8]}.{self.__clock.now().strftime('%Y%m%d%H%M%S')}.db"
