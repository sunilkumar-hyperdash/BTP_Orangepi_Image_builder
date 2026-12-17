from injector import Injector

from common.cqrs.actuators.local_async_actuators import \
    build_local_async_actuator
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.command_bus.infrastructure.local_command_handler import \
    build_local_command_handler
from common.cqrs.command_bus.infrastructure.local_command_handler import \
    build_local_command_handler_without_repository
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.event_scheduler.cancel_scheduled_events import \
    CancelScheduledEvents
from common.event_scheduler.event_scheduler import EventScheduler
from common.event_scheduler.schedule_event import ScheduleEvent
from common.reset_to_factory_defaults.domain.reset_to_factory_defaults import \
    ResetToFactoryDefaults
from common.reset_to_factory_defaults.domain.reseter_to_factory_defaults \
    import ReseterToFactoryDefaults
from domain.application.data.backup.export_backup import ExportBackup, \
    ExportBackupHandler
from domain.application.data.wipe_user_data.user_data_wiper import \
    UserDataWiper
from domain.application.data.wipe_user_data.wipe_user_data import WipeUserData
from domain.cloud.cloud_actuator import CloudActuator
from domain.cloud.send_status.cloud_device_status_sender import CloudDeviceStatusSender
from domain.cloud.send_status.commands.send_cloud_device_status import SendCloudDeviceStatus
from domain.cloud.upload.request_upload_access import RequestUploadAccess
from domain.cloud.upload.upload_file import UploadFile
from domain.device.buzzer.buzzer_actuator import BuzzerActuator
from domain.device.operations.date_time.set_date_time import SetDateTime
from domain.device.operations.date_time.system_date_time_setter import \
    SystemDateTimeSetter
from domain.device.parameters.device_parameters_updater import \
    DeviceParametersUpdater
from domain.device.parameters.update_steps_until_cuvette import \
    UpdateStepsUntilCuvette
from domain.device.read.device.beep import Beep
from domain.device.read.technique.concentration.technique. \
    technique_definition.create_technique_command import \
    CreateTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique. \
    technique_definition.delete_technique_command import \
    DeleteTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique. \
    technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique. \
    technique_definition.technique_creator import TechniqueDefinitionCreator
from domain.device.read.technique.concentration.technique. \
    technique_definition.technique_deleter import TechniqueDefinitionDeleter
from domain.device.read.technique.concentration.technique. \
    technique_definition.technique_updater import TechniqueDefinitionUpdater
from domain.device.read.technique.concentration.technique. \
    technique_definition.update_technique_command import \
    UpdateTechniqueDefinitionCommand
from domain.device.settings.device_settings_updater import \
    DeviceSettingsUpdater
from domain.device.settings.update_device_settings import UpdateDeviceSettings
from domain.device.system.eject_usb import EjectUsb
from domain.device.system.file_system.copy_file import CopyFile
from domain.device.system.file_system.delete_file import DeleteFile
from domain.device.system.file_system.eject_path import EjectPath
from domain.device.system.file_system.read_file import ReadFile
from domain.device.system.file_system.sync_filesystem import SyncFilesystem
from domain.device.system.file_system.write_file import WriteFile
from domain.device.system.file_system.zip_file import ZipFile
from domain.device.system.file_system.zip_files import ZipFiles
from domain.device.system.reboot import Reboot
from domain.device.system.shutdown import Shutdown
from domain.device.system.shutdown_system import ShutdownSystem
from domain.device.system.system_actuator import SystemActuator
from domain.measure.concentration.historical_data.delete_historical_record \
    import DeleteHistoricalRecord
from domain.measure.concentration.historical_data.export.downloading_exporter \
    import DownloadingExporter
from domain.measure.concentration.historical_data.export. \
    export_data_downloading import ExportDataDownloading
from domain.measure.concentration.historical_data.export.export_data_to_usb \
    import ExportDataToUsb
from domain.measure.concentration.historical_data.export.usb_exporter import \
    UsbExporter
from domain.measure.concentration.historical_data.historical_record_deleter \
    import HistoricalRecordDeleter
from domain.printing.print_absorbance_measure import PrintAbsorbanceMeasure
from domain.printing.print_historical_record import PrintHistoricalRecord
from domain.printing.printer_service import PrinterService
from domain.software_upgrade.run_software_upgrade_post_actions import \
    RunSoftwareUpgradePostActions
from domain.software_upgrade.software_upgrader import SoftwareUpgrader
from domain.software_upgrade.upgrade_software_command import \
    UpgradeSoftwareCommand


# ToDo: Understand why sometimes the command_bus is passed and why sometimes
#  not. There might be a better way to implement these two functions
def register_local_command_handler_without_repository_with_command_bus(
        injector: Injector,
        command_bus: CommandBus,
        event_bus: EventBus):

    command_cls__service_cls = {
        ExportDataDownloading: DownloadingExporter,
        ExportDataToUsb: UsbExporter,
        ExportBackup: ExportBackupHandler,
        WriteFile: SystemActuator,
        ReadFile: SystemActuator,
        SyncFilesystem: SystemActuator,
        DeleteFile: SystemActuator,
        CopyFile: SystemActuator,
        EjectPath: SystemActuator,
        ZipFile: SystemActuator,
        ZipFiles: SystemActuator,
    }
    for command_cls, service_cls in command_cls__service_cls.items():
        command_bus.register(**build_local_command_handler_without_repository(
            injector, command_cls, service_cls, event_bus, command_bus
        ))


def register_local_command_handler_without_repository_no_command_bus(
        injector: Injector, command_bus: CommandBus, event_bus: EventBus):
    command_cls__service_cls = {
        Beep: BuzzerActuator,
        SendCloudDeviceStatus: CloudDeviceStatusSender,
        UpgradeSoftwareCommand: SoftwareUpgrader,
        RunSoftwareUpgradePostActions: SoftwareUpgrader,
        ScheduleEvent: EventScheduler,
        CancelScheduledEvents: EventScheduler,
        ResetToFactoryDefaults: ReseterToFactoryDefaults,
        PrintHistoricalRecord: PrinterService,
        PrintAbsorbanceMeasure: PrinterService,
        UpdateDeviceSettings: DeviceSettingsUpdater,
        UpdateStepsUntilCuvette: DeviceParametersUpdater,
        SetDateTime: SystemDateTimeSetter,
        WipeUserData: UserDataWiper,
        DeleteHistoricalRecord: HistoricalRecordDeleter,
        EjectUsb: SystemActuator,
        Shutdown: SystemActuator,
        ShutdownSystem: SystemActuator,
        Reboot: SystemActuator,
    }
    for command_cls, service_cls in command_cls__service_cls.items():
        command_bus.register(**build_local_command_handler_without_repository(
            injector, command_cls, service_cls, event_bus
        ))


def register_local_command_handler_with_repository(injector: Injector,
                                                   command_bus: CommandBus,
                                                   event_bus: EventBus):
    command_cls__service_repo_clss = {
        UpdateTechniqueDefinitionCommand: (
            TechniqueDefinitionUpdater, TechniqueDefinitionsRepository
        ),
        CreateTechniqueDefinitionCommand: (
            TechniqueDefinitionCreator, TechniqueDefinitionsRepository
        ),
        DeleteTechniqueDefinitionCommand: (
            TechniqueDefinitionDeleter, TechniqueDefinitionsRepository
        )
    }

    for command_cls, (service_cls, repo_cls) in \
            command_cls__service_repo_clss.items():
        command_bus.register(**build_local_command_handler(
            injector, command_cls, service_cls, repo_cls, event_bus
        ))


def register_async_commands(injector: Injector, command_bus: CommandBus,
                            event_bus: EventBus):
    command_cls__service_cls = {
        RequestUploadAccess: CloudActuator,
        UploadFile: CloudActuator
    }
    for command_cls, service_cls in command_cls__service_cls.items():
        command_bus.register(**build_local_async_actuator(
            injector, command_cls, service_cls, event_bus, command_bus
        ))


def command_handlers(injector: Injector, command_bus: CommandBus,
                     event_bus: EventBus):
    register_local_command_handler_without_repository_no_command_bus(
        injector, command_bus, event_bus
    )
    register_local_command_handler_without_repository_with_command_bus(
        injector, command_bus, event_bus
    )
    register_local_command_handler_with_repository(
        injector, command_bus, event_bus
    )
    register_async_commands(injector, command_bus, event_bus)
