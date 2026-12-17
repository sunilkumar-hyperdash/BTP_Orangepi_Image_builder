from injector import Injector

from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.sagas.infrastructure.local_sagas import \
    register_local_saga_effect_handlers, \
    register_local_projection_effect_handlers
from domain.application.data.backup.import_backup_saga import \
    ImportBackupSaga, ImportBackupSagaState
from domain.cloud.send_report.send_report_saga import SendReportSaga, \
    SendReportSagaState
from domain.cloud.upload.upload_file_to_cloud_saga import \
    UploadFileToCloudSaga, UploadFileToCloudSagaState
from domain.device.operations.device_test.all_in_device_test_saga import \
    AllInDeviceTestSaga, AllInDeviceTestSagaState
from domain.device.operations.device_test.nominal_device_test_saga import \
    NominalDeviceTestSaga, NominalDeviceTestSagaState
from domain.device.operations.recent_techniques.recent_techniques_updater \
    import RecentTechniquesUpdater
from domain.device.operations.sat_procedures.read_dark.read_dark_saga import \
    ReadDarkSaga, ReadDarkState
from domain.device.operations.sat_procedures.thermal_system_calibration. \
    thermal_system_calibration_process import ThermalSystemCalibrationProcess, \
    ThermalSystemCalibrationState
from domain.device.operations.sat_procedures.wavelength_calibration_values. \
    wavelength_calibration_values_process import \
    WavelengthCalibrationValuesProcess, WavelengthCalibrationValuesState
from domain.device.operations.wash.wash_process import WashProcess, \
    WashProcessState
from domain.device.read.device.led_reading_saga import LEDReadingSaga, \
    LEDReadingSagaState
from domain.device.read.technique.absorbance.measure_absorbance_saga import \
    MeasureAbsorbanceSaga, MeasureAbsorbanceSagaState
from domain.device.read.technique.concentration.technique. \
    concentration_technique_saga import ConcentrationTechnique, \
    ConcentrationTechniqueState
from domain.device.read.technique.concentration.technique. \
    technique_parameters.technique_parameters_updater import \
    TechniqueParametersUpdater
from domain.device.read.technique.sum_placing.bts_place_sum_saga import \
    BtsPlaceSumSaga, PlaceSumSagaState
from domain.device.status.device_status_projection import DeviceStatusProjection
from domain.device.temperature.temperature_saga import TemperatureSaga, TemperatureSagaState

logger = get_logger(__name__)


SAGA_SERVICE__SAGA_STATE_TYPE = {
    MeasureAbsorbanceSaga: MeasureAbsorbanceSagaState,
    ConcentrationTechnique: ConcentrationTechniqueState,
    BtsPlaceSumSaga: PlaceSumSagaState,
    LEDReadingSaga: LEDReadingSagaState,
    TemperatureSaga: TemperatureSagaState,
    WashProcess: WashProcessState,
    SendReportSaga: SendReportSagaState,
    UploadFileToCloudSaga: UploadFileToCloudSagaState,
    NominalDeviceTestSaga: NominalDeviceTestSagaState,
    AllInDeviceTestSaga: AllInDeviceTestSagaState,
    WavelengthCalibrationValuesProcess: WavelengthCalibrationValuesState,
    ReadDarkSaga: ReadDarkState,
    ThermalSystemCalibrationProcess: ThermalSystemCalibrationState,
    ImportBackupSaga: ImportBackupSagaState,
}

LOCAL_PROJECTION_SERVICES = [
    TechniqueParametersUpdater, RecentTechniquesUpdater, DeviceStatusProjection
]


def register_by_params(injector: Injector, command_bus: CommandBus,
                       event_bus: EventBus):
    for service, state_type in SAGA_SERVICE__SAGA_STATE_TYPE.items():
        register_local_saga_effect_handlers(
            injector, service, state_type, event_bus, command_bus
        )

    for service in LOCAL_PROJECTION_SERVICES:
        register_local_projection_effect_handlers(
            injector, service, event_bus, command_bus
        )
