from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes
from common.cqrs.error.application_errror_response import ApplicationErrorResponse


# CODES 00001 - 00099
class UtilitiesMessages:
    @staticmethod
    def usb_device_not_found() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.USB_DEVICE_NOT_FOUND.value,
                                        message="USB device not found")

    @staticmethod
    def export_backup_failed() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.EXPORT_BACKUP_FAILED.value,
                                        message="Export backup failed")

    @staticmethod
    def import_backup_failed() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.IMPORT_BACKUP_FAILED.value,
                                        message="Import backup failed")

    @staticmethod
    def file_not_found_on_usb_device() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.FILE_NOT_FOUND_ON_USB_DEVICE.value,
                                        message="File not found on USB device")

    @staticmethod
    def incompatible_import_backup_version(backup_version: str, current_version: str) -> ApplicationErrorResponse:
        values = [backup_version, current_version]
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.INCOMPATIBLE_IMPORT_BACKUP_VERSION.value,
                                        message=f"The backup file version {backup_version} is not compatible with the "
                                                f"current software version {current_version}",
                                        list_value=values)

    @staticmethod
    def database_not_configured_with_filesystem(database_url: str) -> ApplicationErrorResponse:
        values = [database_url]
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.UTILITIES,
                                        code=ApplicationErrorCodes.DATABASE_NOT_CONFIGURED_WITH_FILESYSTEM.value,
                                        message=f"Database_url must be configured to use filesystem: {database_url}",
                                        list_value=values)
