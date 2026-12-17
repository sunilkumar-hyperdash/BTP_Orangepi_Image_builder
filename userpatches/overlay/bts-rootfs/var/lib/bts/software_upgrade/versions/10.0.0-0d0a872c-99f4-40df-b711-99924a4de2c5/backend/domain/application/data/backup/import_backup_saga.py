from dataclasses import dataclass
from sqlite3 import Connection
from typing import Union, Tuple

from injector import inject
from polypie import polymorphic

from adapter.input.controller.custom_exception import CustomException
from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH, PhotometerConfig
from apps.api.database import truncate_all_business_tables
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.cqrs.sagas.end_saga import EndSaga
from common.cqrs.sagas.state import evolve
from domain.application.data.backup.import_backup import ImportBackup, BackupImported, BackupFailed
from domain.device.system.file_system.file_system import FileSystem
from domain.device.system.system import System
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer


@dataclass(frozen=True)
class ImportBackupSagaState:
    pass


@dataclass(frozen=True)
class CheckingBackupCompatibility:
    pass


@dataclass(frozen=True)
class CreatingCurrentDatabaseBackup:
    pass


@dataclass(frozen=True)
class ImportingBackupDatabase:
    pass


@dataclass(frozen=True)
class RestoringCurrentDatabase:
    pass


class ImportBackupSaga:

    @inject
    def __init__(self,
                 local_software_version_container: LocalSoftwareVersionsContainer,
                 config: PhotometerConfig,
                 system: System,
                 file_system: FileSystem,
                 connection: Connection) -> None:
        self.__local_software_version_container = local_software_version_container
        self.__config = config
        self.__system = system
        self.__file_system = file_system
        self.__connection = connection
        device_current_version_id = local_software_version_container.get_current_version_id()
        if not device_current_version_id:
            device_current_version_id = "none"
        self.__get_release_version = device_current_version_id.split("-")[0]

    @polymorphic
    def handle(self, _: ImportBackupSagaState, effect: ImportBackup):
        if not self.__system.is_usb_mounted(BASE_USB_DRIVE_PATH):
            custom_error = AppValidationMessages.utilities().usb_device_not_found()
            raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

        if not self.__file_system.path_exists(f"{BASE_USB_DRIVE_PATH}{effect.backup_file_name}"):
            custom_error = AppValidationMessages.utilities().file_not_found_on_usb_device()
            raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

        next_state = CheckingBackupCompatibility()
        return next_state, [effect]

    @polymorphic
    def handle(self, state: CheckingBackupCompatibility, effect: ImportBackup):
        is_compatible_version, current_version, backup_version =  \
            self.__check_if_backup_database_version_is_compatible_with_current_software_version(
                f"{BASE_USB_DRIVE_PATH}{effect.backup_file_name}")
        if not is_compatible_version:
            custom_error = AppValidationMessages.utilities().incompatible_import_backup_version(backup_version,
                                                                                                current_version)
            raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

        next_state = evolve(state, CreatingCurrentDatabaseBackup)
        return next_state, [effect]

    @polymorphic
    def handle(self, state: CreatingCurrentDatabaseBackup, effect: ImportBackup):
        if self.__config.database_url[:5] != "file:":
            custom_error = AppValidationMessages.utilities().incompatible_import_backup_version(
                self.__config.database_url)
            raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

        self.__create_current_database_security_backup()
        next_state = evolve(state, ImportingBackupDatabase)
        return next_state, [effect]

    @polymorphic
    def handle(self, state: ImportingBackupDatabase, effect: ImportBackup):
        try:
            truncate_all_business_tables(self.__connection)
            backup_database = f"{BASE_USB_DRIVE_PATH}{effect.backup_file_name}"
            if backup_database[:5] != "file:":
                backup_database = "file:///" + backup_database.replace("\\", "/")
            self.__import_tables(from_database=backup_database, to=self.__connection)
            return None, [BackupImported(effect.operation_id), EndSaga()]
        except Exception as err:
            next_state = evolve(state, RestoringCurrentDatabase)
            return next_state, [BackupFailed(operation_id=effect.operation_id,
                                             error_message=str(err))]

    @polymorphic
    def handle(self, state: Union[ImportBackupSagaState, RestoringCurrentDatabase], _: BackupFailed):
        if isinstance(state, RestoringCurrentDatabase):
            local_database_url = self.__config.database_url.replace("file://", "").replace("file:", "")
            self.__restore_current_database_from_security_backup(self.__connection,
                                                                 local_database_url,
                                                                 self.__get_release_version)
        return None, [EndSaga()]

    # region Private methods

    def __check_if_backup_database_version_is_compatible_with_current_software_version(self, backup_database: str) \
            -> Tuple[bool, str, str]:
        current_version_id = self.__get_release_version
        backup_database_version_id = self.__get_backup_version_id(backup_database)
        is_compatible_version = True if current_version_id == backup_database_version_id else False
        return is_compatible_version, current_version_id, backup_database_version_id

    @staticmethod
    def __get_backup_version_id(backup_database: str) -> str:
        # database backup file is composed of:
        # bts_prefix.short_version_id.datetime.db_extension
        if not backup_database:
            return "none"
        return backup_database.split(".")[1]

    def __create_current_database_security_backup(self) -> None:
        local_database_url = self.__config.database_url.replace("file://", "").replace("file:", "")
        version_id = self.__get_release_version
        database_bak_file = self.__get_database_bak_file_name(local_database_url, version_id)
        if self.__file_system.path_exists(database_bak_file):
            self.__file_system.delete(database_bak_file)
        self.__file_system.copy(local_database_url, database_bak_file)

    @staticmethod
    def __import_tables(from_database: str, to: Connection) -> None:
        to.execute(f"ATTACH DATABASE '{from_database}' AS from_")
        tables = to.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table') AND name NOT LIKE '%yoyo%' "
            "AND name NOT LIKE 'device_parameters';").fetchall()
        for table in tables:
            to.execute(f'INSERT INTO {table[0]} SELECT * FROM from_.{table[0]}')
        to.commit()
        to.execute(f"DETACH DATABASE 'from_'")

    def __restore_current_database_from_security_backup(self,
                                                        connection: Connection,
                                                        database_url: str,
                                                        version_id: str) -> None:
        database_security_bak_file = self.__get_database_bak_file_name(database_url, version_id)
        if self.__file_system.path_exists(database_url):
            connection.close()
            self.__file_system.delete(database_url)
        self.__file_system.copy(database_security_bak_file, database_url)

    @staticmethod
    def __get_database_bak_file_name(database_url: str, version_id: str) -> str:
        return f'{database_url}.backup.{version_id}'

    # endregion
