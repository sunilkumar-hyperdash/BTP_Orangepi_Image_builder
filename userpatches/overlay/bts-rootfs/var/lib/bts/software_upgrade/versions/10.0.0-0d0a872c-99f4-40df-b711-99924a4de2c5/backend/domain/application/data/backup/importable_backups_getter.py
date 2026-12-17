from datetime import datetime
from typing import Dict, List

from injector import inject

from adapter.input.controller.custom_exception import CustomException
from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.application.data.backup.importable_backups import ImportableBackups
from domain.device.system.file_system.file_system import FileSystem
from domain.device.system.system import System


class ImportableBackupsGetter(QueryHandler):
    @inject
    def __init__(self,
                 system: System,
                 file_system: FileSystem):
        self.__system = system
        self.__file_system = file_system

    def execute(self, query) -> Dict[str, List[ImportableBackups]]:
        try:
            if not self.__system.is_usb_mounted(BASE_USB_DRIVE_PATH):
                custom_error = AppValidationMessages.utilities().usb_device_not_found()
                raise CustomException(custom_error.message, custom_error.error_type, custom_error.code,
                                      custom_error.source, custom_error.list_value)

            backup_files = self.__file_system.list(BASE_USB_DRIVE_PATH, "bts.*.db")
            importable_backups = [ImportableBackups(name=file_name,
                                                    version=file_name.split(".")[1],
                                                    date=datetime.strptime(file_name.split(".")[2], "%Y%m%d%H%M%S")
                                                    )
                                  for file_name in backup_files]
            return {'backup_files': importable_backups}

        except Exception as err:
            custom_error = AppValidationMessages.utilities().import_backup_failed()
            message = f"{custom_error.message} {err}"
            raise CustomException(message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)
