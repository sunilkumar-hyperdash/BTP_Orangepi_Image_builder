from injector import Injector

from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.event_bus.infrastructure.projection_event_handler import build_projection_event_handler
from domain.application.context_error_reporting.context_error_report_creator import ContextErrorReportCreator
from domain.application.context_error_reporting.error_in_context_occurred import ErrorInContextOccurred
from domain.fw_version.current_fw_version_fetched_timeout_event import CurrentFWVersionFetchedTimeoutEvent
from domain.fw_version.fw_version_setter import FWVersionSetterTimeout
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_function_calculated \
    import ThermalSystemCalibrationFunctionCalculated
from domain.device.parameters.device_parameters_updater import DeviceParametersUpdater
from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.measure.concentration.historical_data.historical_data_projection import HistoricalDataProjection
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record_deleted import HistoricalRecordDeleted
from domain.measure.concentration.quality_control.quality_control_measure_projection import \
    QualityControlMeasureProjection
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured
from domain.notification.notifier import Notifier
from domain.software_upgrade.software_upgrade_available import SoftwareUpgradeAvailable
from domain.software_upgrade.software_upgrade_checker import SoftwareUpgradeChecker
from domain.software_upgrade.software_upgrade_time_between_checks_expired import SoftwareUpgradeTimeBetweenChecksExpired


event_cls__projection_cls__repository_cls = [
    (QualityControlMeasured, QualityControlMeasureProjection, QualityControlMeasureRepository),
    (HistoricalRecordDeleted, QualityControlMeasureProjection, QualityControlMeasureRepository),
    (QualityControlMeasured, HistoricalDataProjection, HistoricalDataRepository),
    (ConcentrationSampleMeasured, HistoricalDataProjection, HistoricalDataRepository),
    (ConcentrationCalibrationMeasured, HistoricalDataProjection, HistoricalDataRepository),
    (ConcentrationBlankMeasured, HistoricalDataProjection, HistoricalDataRepository),
    (AbsorbanceMeasured, HistoricalDataProjection, HistoricalDataRepository),
    (ThermalSystemCalibrationFunctionCalculated, DeviceParametersUpdater, None),
    (SoftwareUpgradeTimeBetweenChecksExpired, SoftwareUpgradeChecker, None),
    (SoftwareUpgradeAvailable, Notifier, None),
    (ErrorInContextOccurred, ContextErrorReportCreator, None),
    (CurrentFWVersionFetchedTimeoutEvent, FWVersionSetterTimeout, None)
]


def event_handlers(injector: Injector, event_bus: EventBus):
    for event_type, service_type, projection_repository in event_cls__projection_cls__repository_cls:
        event_bus.subscribe(
            **build_projection_event_handler(
                injector, event_type, service_type, projection_repository
            )
        )
