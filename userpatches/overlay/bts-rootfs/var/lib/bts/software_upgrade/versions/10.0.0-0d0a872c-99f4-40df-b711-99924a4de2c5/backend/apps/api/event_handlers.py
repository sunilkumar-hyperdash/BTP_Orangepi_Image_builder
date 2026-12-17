from injector import Injector

from adapter.output.socket_io.event_to_socket_io_bridge import \
    EventToSocketIOBridge
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.event_bus.infrastructure.projection_event_handler import \
    build_projection_event_handler
from domain.application.context_error_reporting.context_error_report_created \
    import ContextErrorReportCreated
from domain.application.data.backup.export_backup import BackupExported
from domain.application.data.backup.import_backup import BackupImported, \
    BackupFailed
from domain.cloud.send_report.send_report import SendReportFailed, ReportSent, \
    SendReportProgressed
from domain.device.operations.date_time.current_date_time_fetched import \
    CurrentDateTimeFetched
from domain.device.operations.date_time.current_date_time_updated import \
    CurrentDateTimeUpdated
from domain.device.operations.date_time.system_date_time_setter import \
    SystemDateTimeSetter
from domain.device.operations.recent_techniques.recent_techniques_updated \
    import RecentTechniquesUpdated
from domain.device.operations.sat_procedures.read_dark.events.dark_read_done import \
    DarkReadDone
from domain.device.operations.sat_procedures.read_dark.events.read_dark_cancelled import ReadDarkCancelled
from domain.device.operations.sat_procedures.read_dark.events.read_dark_started \
    import ReadDarkStarted
from domain.device.operations.sat_procedures.thermal_system_calibration. \
    thermal_system_calibration_function_calculated \
    import ThermalSystemCalibrationFunctionCalculated
from domain.device.operations.sat_procedures.wavelength_calibration_values. \
    all_wavelengths_calibrated import \
    AllWavelengthsCalibrated
from domain.device.operations.wash.events import WashingDone, WashingStarted
from domain.device.parameters.StepsUntilCuvetteUpdated import \
    StepsUntilCuvetteUpdated
from domain.device.read.technique.absorbance.calculators. \
    could_not_calculate_absorbance import CouldNotCalculateAbsorbance
from domain.device.read.technique.absorbance.events.absorbance_baseline_measured import AbsorbanceBaselineMeasured
from domain.device.read.technique.absorbance.events.absorbance_measure_cancelled \
    import AbsorbanceMeasureCancelled
from domain.device.read.technique.absorbance.events.absorbance_measured_event \
    import AbsorbanceMeasured
from domain.device.read.technique.baseline.concentration_baseline_measured \
    import ConcentrationBaselineMeasured
from domain.device.read.technique.baseline.could_not_calibrate_baseline import \
    CouldNotCalibrateBaseline
from domain.device.read.technique.concentration.blank. \
    concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration. \
    concentration_calibration_measured import ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample. \
    concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.technique. \
    concentration_measure_cancelled import ConcentrationMeasureCancelled
from domain.device.read.technique.concentration.technique.kinetic.end_sampling \
    import EndSampling
from domain.device.read.technique.concentration.technique.kinetic. \
    partial_measure_available import PartialMeasureAvailable
from domain.device.read.technique.concentration.technique. \
    kinetic.start_sampling import StartSampling
from domain.device.read.technique.concentration.technique.technique_definition.techniques_carryover_volume_updated import \
    TechniquesCarryoverVolumeUpdated
from domain.device.read.technique.concentration.technique. \
    technique_parameters.technique_parameters_updated import \
    TechniqueParametersUpdated
from domain.device.read.technique.sum_placing.pump_on_timeout import PumpOnTimeout
from domain.device.read.technique.sum_placing.pump_progress import PumpProgress
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.sipping_started import \
    SippingStarted
from domain.device.read.technique.sum_placing.spitting_started import \
    SpittingStarted
from domain.device.read.technique.sum_placing.stabilization_time_progress \
    import StabilizationProgress
from domain.device.read.technique.sum_placing.start_incubating import \
    StartIncubating
from domain.device.read.technique.sum_placing.start_stabilizing import \
    StartStabilizing
from domain.device.read.technique.sum_placing.waiting_for_sum import \
    WaitingForSum
from domain.device.settings.device_settings_updated import DeviceSettingsUpdated
from domain.device.status.device_not_ready_for_operation import \
    DeviceNotReadyForOperation
from domain.device.status.device_ready_for_operation import \
    DeviceReadyForOperation
from domain.device.status.photometry_status.photometry_status_events import PhotometryStatusReceivedEvent, \
    PhotometryStatusReceivedTimeoutEvent, PhotometryStatusPublisherEvent
from domain.device.status.photometry_status.photometry_status_handler import PhotometryStatusQueryHandler
from domain.device.system.eject_usb_failed import EjectUsbFailed
from domain.device.system.usb_ejected import UsbEjected
from domain.device.temperature.events.system_temperature_setting_timeout import \
    SystemTemperatureSettingTimeout
from domain.device.temperature.events.temperature_changed import TemperatureChanged
from domain.device.temperature.events.temperature_reached import TemperatureReached
from domain.device.temperature.events.temperature_stabilization_progress import TemperatureStabilizationProgress
from domain.device.temperature.events.temperature_stabilized import \
    TemperatureStabilized
from domain.fw_version.current_fw_version_fetched_event import \
    CurrentFWVersionFetchedEvent
from domain.fw_version.fw_version_checked_event import FirmwareVersionChecked
from domain.fw_version.fw_version_checker import FWVersionChecker
from domain.fw_version.fw_version_repository import \
    FWVersionRepository
from domain.fw_version.fw_version_setter import \
    FWVersionSetter
from domain.measure.concentration.historical_data.export. \
    data_exported_downloading import DataExportedDownloading
from domain.measure.concentration.historical_data.export.data_exported_to_usb \
    import DataExportedToUsb
from domain.measure.concentration.historical_data.historical_record_deleted \
    import HistoricalRecordDeleted
from domain.measure.concentration.historical_data.historical_record_updated \
    import HistoricalRecordListUpdated
from domain.measure.concentration.quality_control.quality_control_measured \
    import QualityControlMeasured
from domain.notification.software_upgrade_available_notification import \
    SoftwareUpgradeAvailableNotification
from domain.printing.printing_end import PrintingDoneEvent
from domain.software_upgrade.software_upgrade_done_event import \
    SoftwareUpgradeDone
from domain.software_upgrade.software_upgrade_error_event import \
    SoftwareUpgradeFailed
from domain.software_upgrade.software_upgrade_start_event import \
    SoftwareUpgradeStarted


def subscribe_events_without_repository(injector: Injector,
                                        event_bus: EventBus):
    event_handlers = {
        StartSampling: [EventToSocketIOBridge],
        EndSampling: [EventToSocketIOBridge],
        AbsorbanceBaselineMeasured: [EventToSocketIOBridge],
        AbsorbanceMeasured: [EventToSocketIOBridge],
        SoftwareUpgradeStarted: [EventToSocketIOBridge],
        SoftwareUpgradeDone: [EventToSocketIOBridge],
        SoftwareUpgradeFailed: [EventToSocketIOBridge],
        TemperatureChanged: [EventToSocketIOBridge],
        TemperatureReached: [EventToSocketIOBridge],
        TemperatureStabilized: [EventToSocketIOBridge],
        WaitingForSum: [EventToSocketIOBridge],
        SippingStarted: [EventToSocketIOBridge],
        SpittingStarted: [EventToSocketIOBridge],
        PumpingDone: [EventToSocketIOBridge],
        PumpOnTimeout: [EventToSocketIOBridge],
        ConcentrationBaselineMeasured: [EventToSocketIOBridge],
        ConcentrationSampleMeasured: [EventToSocketIOBridge],
        ConcentrationCalibrationMeasured: [EventToSocketIOBridge],
        ConcentrationBlankMeasured: [EventToSocketIOBridge],
        HistoricalRecordDeleted: [EventToSocketIOBridge],
        HistoricalRecordListUpdated: [EventToSocketIOBridge],
        QualityControlMeasured: [EventToSocketIOBridge],
        PumpProgress: [EventToSocketIOBridge],
        TechniqueParametersUpdated: [EventToSocketIOBridge],
        PartialMeasureAvailable: [EventToSocketIOBridge],
        StartIncubating: [EventToSocketIOBridge],
        WashingStarted: [EventToSocketIOBridge],
        WashingDone: [EventToSocketIOBridge],
        ApplicationErrorOccurred: [EventToSocketIOBridge],
        DeviceReadyForOperation: [EventToSocketIOBridge],
        DeviceNotReadyForOperation: [EventToSocketIOBridge],
        PrintingDoneEvent: [EventToSocketIOBridge],
        ConcentrationMeasureCancelled: [EventToSocketIOBridge],
        AbsorbanceMeasureCancelled: [EventToSocketIOBridge],
        CurrentDateTimeFetched: [SystemDateTimeSetter],
        CurrentDateTimeUpdated: [EventToSocketIOBridge],
        StabilizationProgress: [EventToSocketIOBridge],
        TemperatureStabilizationProgress: [EventToSocketIOBridge],
        RecentTechniquesUpdated: [EventToSocketIOBridge],
        AllWavelengthsCalibrated: [EventToSocketIOBridge],
        ReadDarkStarted: [EventToSocketIOBridge],
        DarkReadDone: [EventToSocketIOBridge],
        SoftwareUpgradeAvailableNotification: [EventToSocketIOBridge],
        StartStabilizing: [EventToSocketIOBridge],
        ThermalSystemCalibrationFunctionCalculated: [EventToSocketIOBridge],
        StepsUntilCuvetteUpdated: [EventToSocketIOBridge],
        DataExportedDownloading: [EventToSocketIOBridge],
        DataExportedToUsb: [EventToSocketIOBridge],
        CouldNotCalibrateBaseline: [EventToSocketIOBridge],
        CouldNotCalculateAbsorbance: [EventToSocketIOBridge],
        ReportSent: [EventToSocketIOBridge],
        SendReportFailed: [EventToSocketIOBridge],
        SendReportProgressed: [EventToSocketIOBridge],
        ContextErrorReportCreated: [EventToSocketIOBridge],
        EjectUsbFailed: [EventToSocketIOBridge],
        UsbEjected: [EventToSocketIOBridge],
        SystemTemperatureSettingTimeout: [EventToSocketIOBridge],
        BackupExported: [EventToSocketIOBridge],
        BackupImported: [EventToSocketIOBridge],
        BackupFailed: [EventToSocketIOBridge],
        PhotometryStatusReceivedEvent: [FWVersionChecker, PhotometryStatusQueryHandler, ],
        PhotometryStatusReceivedTimeoutEvent: [FWVersionChecker, PhotometryStatusQueryHandler],
        PhotometryStatusPublisherEvent: [EventToSocketIOBridge],
        FirmwareVersionChecked: [EventToSocketIOBridge],
        TechniquesCarryoverVolumeUpdated: [EventToSocketIOBridge],
        DeviceSettingsUpdated: [EventToSocketIOBridge],
        ReadDarkCancelled: [EventToSocketIOBridge]
    }

    for event_cls, service_cls in event_handlers.items():
        for service in service_cls:
            event_bus.subscribe(
                **build_projection_event_handler(injector, event_cls, service)
            )


def subscribe_events_with_repository(injector: Injector, event_bus: EventBus):
    event_cls__service_cls_repository_cls = {
        CurrentFWVersionFetchedEvent: (FWVersionSetter, FWVersionRepository)
    }
    for event_cls, (service_cls, repository_cls) in \
            event_cls__service_cls_repository_cls.items():
        event_bus.subscribe(
            **build_projection_event_handler(
                injector, event_cls, service_cls, repository_cls
            )
        )


def api_event_handlers(injector: Injector, event_bus: EventBus):
    subscribe_events_without_repository(injector, event_bus)
    subscribe_events_with_repository(injector, event_bus)
