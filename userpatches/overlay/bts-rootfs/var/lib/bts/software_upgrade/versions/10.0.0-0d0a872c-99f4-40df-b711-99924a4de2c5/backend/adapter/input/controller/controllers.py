import flask
from flask import request, send_from_directory
from flask_socketio import SocketIO, emit

from adapter.output.logging.logger import get_logger
from apps.api.app.api_type_hooks import TypeHooks
from apps.api.app.tools import to_message_response, hydrate_object, from_javascript, to_javascript
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.query_bus.domain.query_bus import QueryBus
from common.ip.domain.query import ReadIpAddressQuery
from common.reset_to_factory_defaults.domain.reset_to_factory_defaults import ResetToFactoryDefaults
from domain.application.context_error_reporting.create_context_error_report import CreateContextErrorReport
from domain.application.context_error_reporting.error_in_context_occurred import ErrorInContextOccurred
from domain.application.context_error_reporting.get_application_context_error_report import \
    GetApplicationContextErrorReport
from domain.application.data.backup.export_backup import ExportBackup
from domain.application.data.backup.get_importable_backups import GetImportableBackupsQuery
from domain.application.data.backup.import_backup import ImportBackup
from domain.application.data.wipe_user_data.wipe_user_data import WipeUserData
from domain.cloud.internet_status.is_connected_to_internet_query import IsConnectedToInternetQuery
from domain.cloud.send_report.send_report import SendReport
from domain.device.information.get_device_information import GetDeviceInformation
from domain.device.information.get_device_oem_query import GetDeviceOemQuery
from domain.device.operations.date_time.set_date_time import SetDateTime
from domain.device.operations.device_test.cancel_all_in_device_test import CancelAllInDeviceTest
from domain.device.operations.device_test.cancel_nominal_device_test import CancelNominalDeviceTest
from domain.device.operations.device_test.start_all_in_device_test import StartAllInDeviceTest
from domain.device.operations.device_test.start_nominal_device_test import StartNominalDeviceTest
from domain.device.operations.recent_techniques.get_recent_techniques import GetRecentTechniques
from domain.device.operations.sat_procedures.read_dark.commands.cancel_read_dark import CancelReadDark
from domain.device.operations.sat_procedures.read_dark.commands.read_dark import ReadDark
from domain.device.operations.sat_procedures.thermal_system_calibration.calibrate_thermal_system_function import \
    CalibrateThermalSystemFunction
from domain.device.operations.sat_procedures.thermal_system_calibration.cancel_thermal_system_calibration import \
    CancelThermalSystemCalibration
from domain.device.operations.sat_procedures.thermal_system_calibration.set_raw_high_thermal_system_calibration_value \
    import SetRawHighThermalSystemCalibrationValue
from domain.device.operations.sat_procedures.thermal_system_calibration.set_raw_low_thermal_system_calibration_value \
    import SetRawLowThermalSystemCalibrationValue
from domain.device.operations.sat_procedures.wavelength_calibration_values.calibrate_all_wavelengths import \
    CalibrateAllWavelengths
from domain.device.operations.sat_procedures.wavelength_calibration_values.cancel_calibrate_all_wavelengths import \
    CancelCalibrateAllWavelengths
from domain.device.operations.usb.is_usb_mounted_query import IsUsbMountedQuery
from domain.device.operations.wash.commands import Wash
from domain.device.parameters.get_device_parameters import GetDeviceParametersQuery
from domain.device.parameters.update_steps_until_cuvette import UpdateStepsUntilCuvette
from domain.device.read.technique.absorbance.commands.cancel_absorbance_measure import CancelAbsorbanceMeasure
from domain.device.read.technique.absorbance.commands.measure_absorbance import MeasureAbsorbance
from domain.device.read.technique.absorbance.commands.measure_absorbance_baseline import MeasureAbsorbanceBaseline
from domain.device.read.technique.absorbance.commands.reset_absorbance_process import ResetAbsorbanceProcess
from domain.device.read.technique.concentration.baseline.measure_concentration_baseline import \
    MeasureConcentrationBaseline
from domain.device.read.technique.concentration.blank.measure_concentration_blank import MeasureConcentrationBlank
from domain.device.read.technique.concentration.blank.measure_concentration_blank_replica import \
    MeasureConcentrationBlankReplica
from domain.device.read.technique.concentration.calibration.measure_concentration_calibration import \
    MeasureConcentrationCalibration
from domain.device.read.technique.concentration.calibration.measure_concentration_calibration_replica import \
    MeasureConcentrationCalibrationReplica
from domain.device.read.technique.concentration.quality_control.measure_concentration_quality_control import \
    MeasureQualityControl
from domain.device.read.technique.concentration.sample.measure_concentration_sample import MeasureConcentrationSample
from domain.device.read.technique.concentration.sample.measure_concentration_sample_replica import \
    MeasureConcentrationSampleReplica
from domain.device.read.technique.concentration.technique.cancel_concentration_measure import CancelConcentrationMeasure
from domain.device.read.technique.concentration.technique.remove_concentration_replica import RemoveConcentrationReplica
from domain.device.read.technique.concentration.technique.reset_to_ready_for_sampling import ResetToReadyForSampling
from domain.device.read.technique.concentration.technique.start_technique import StartTechnique
from domain.device.read.technique.concentration.technique.technique_definition.create_technique_command import \
    CreateTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique.technique_definition.delete_technique_command import \
    DeleteTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique.technique_definition.queries import \
    GetAllTechniqueDefinitionsQuery, \
    GetOneTechniqueDefinitionQuery
from domain.device.read.technique.concentration.technique.technique_definition.update_technique_command import \
    UpdateTechniqueDefinitionCommand
from domain.device.read.technique.concentration.technique.technique_parameters.get_technique_parameters_query import \
    GetTechniqueParametersQuery
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.read.technique.sum_placing.spit import Spit
from domain.device.read.technique.sum_placing.sum_placed import SUMPlaced
from domain.device.read.technique.sum_placing.sum_removed import SUMRemoved
from domain.device.settings.get_device_settings import GetDeviceSettingsQuery
from domain.device.settings.update_device_settings import UpdateDeviceSettings
from domain.device.status.get_device_status import GetDeviceStatus
from domain.device.status.photometry_status.photometry_status_queries import PhotometryStatusQuery
from domain.device.system.eject_usb import EjectUsb
from domain.device.system.reboot import Reboot
from domain.device.system.shutdown import Shutdown
from domain.device.system.shutdown_system import ShutdownSystem
from domain.fw_version.check_fw_version_query import CheckFirmwareVersionQuery
from domain.fw_version.fw_version_query import GetFWVersionQuery
from domain.measure.concentration.historical_data.delete_historical_record import DeleteHistoricalRecord
from domain.measure.concentration.historical_data.export.export_data_downloading import ExportDataDownloading
from domain.measure.concentration.historical_data.export.export_data_to_usb import ExportDataToUsb
from domain.measure.concentration.historical_data.get_historical_data import GetHistoricalDataQuery
from domain.measure.concentration.quality_control.queries import GetQualityControlMeasuresQuery, \
    GetLastNQualityControlMeasuresQuery
from domain.printing.print_absorbance_measure import PrintAbsorbanceMeasure
from domain.printing.print_historical_record import PrintHistoricalRecord
from domain.software_upgrade.get_software_upgrade_information_query import GetSoftwareUpgradeInformationQuery
from domain.software_upgrade.run_software_upgrade_post_actions import RunSoftwareUpgradePostActions
from domain.software_upgrade.upgrade_software_command import UpgradeSoftwareCommand


def disable_jinja_shit_so_injector_does_not_break_on_loading(a_photometer_api_app):
    a_photometer_api_app.jinja_env.globals = {}
    return a_photometer_api_app


photometer_api_app = disable_jinja_shit_so_injector_does_not_break_on_loading(flask.Flask(__name__))
photometer_api_app.config['SECRET_KEY'] = 'secret!'
photometer_api = flask.Blueprint('photometer_api', __name__)
socketio_app = SocketIO(photometer_api_app, async_mode=None, cors_allowed_origins="*", ping_timeout=600,
                        ping_interval=10)

logger = get_logger(__name__)


def command_controller(command_bus: CommandBus, type_hooks: TypeHooks):
    def dispatch_command_request():
        client_request = request.json
        logger.info("Command was received: %s", client_request['command'])
        available_commands = {
            'CalibrateThermalSystem': CalibrateThermalSystemFunction,
            'CalibrateAllWavelengths': CalibrateAllWavelengths,
            'CancelAllInDeviceTest': CancelAllInDeviceTest,
            'CancelAbsorbanceMeasure': CancelAbsorbanceMeasure,
            'CancelConcentrationMeasure': CancelConcentrationMeasure,
            'CancelNominalDeviceTest': CancelNominalDeviceTest,
            'CancelThermalSystemCalibration': CancelThermalSystemCalibration,
            'CancelCalibrateAllWavelengths': CancelCalibrateAllWavelengths,
            'CancelReadDark': CancelReadDark,
            'DeleteHistoricalRecord': DeleteHistoricalRecord,
            'EjectUsb': EjectUsb,
            'ExportBackup': ExportBackup,
            'ExportDataDownloading': ExportDataDownloading,
            'ExportDataToUSB': ExportDataToUsb,
            'ImportBackup': ImportBackup,
            'MeasureAbsorbanceBaseline': MeasureAbsorbanceBaseline,
            'MeasureAbsorbance': MeasureAbsorbance,
            'MeasureConcentrationBaseline': MeasureConcentrationBaseline,
            'MeasureConcentrationSample': MeasureConcentrationSample,
            'MeasureConcentrationSampleReplica': MeasureConcentrationSampleReplica,
            'MeasureConcentrationCalibration': MeasureConcentrationCalibration,
            'MeasureConcentrationCalibrationReplica': MeasureConcentrationCalibrationReplica,
            'MeasureConcentrationBlank': MeasureConcentrationBlank,
            'MeasureConcentrationBlankReplica': MeasureConcentrationBlankReplica,
            'MeasureConcentrationQualityControl': MeasureQualityControl,
            'PrintAbsorbanceMeasure': PrintAbsorbanceMeasure,
            'PrintHistoricalRecord': PrintHistoricalRecord,
            'Reboot': Reboot,
            'ReadDark': ReadDark,
            'RemoveConcentrationReplica': RemoveConcentrationReplica,
            'ResetAbsorbanceProcess': ResetAbsorbanceProcess,
            'ResetToFactoryDefaults': ResetToFactoryDefaults,
            'ResetToReadyForSample': ResetToReadyForSampling,
            'SetDateTime': SetDateTime,
            'SetRawLowThermalSystemCalibrationValue': SetRawLowThermalSystemCalibrationValue,
            'SetRawHighThermalSystemCalibrationValue': SetRawHighThermalSystemCalibrationValue,
            'SendReport': SendReport,
            'RunSoftwareUpgradePostActions': RunSoftwareUpgradePostActions,
            'Shutdown': Shutdown,
            'ShutdownSystem': ShutdownSystem,
            'Sip': Sip,
            'Spit': Spit,
            'StartAllInDeviceTest': StartAllInDeviceTest,
            'StartNominalDeviceTest': StartNominalDeviceTest,
            'StartTechnique': StartTechnique,
            'UpdateDeviceSettings': UpdateDeviceSettings,
            'UpgradeSoftwareCommand': UpgradeSoftwareCommand,
            'UpdateStepsUntilCuvette': UpdateStepsUntilCuvette,
            'UpdateTechniqueDefinition': UpdateTechniqueDefinitionCommand,
            'CreateContextErrorReport': CreateContextErrorReport,
            'CreateTechniqueDefinition': CreateTechniqueDefinitionCommand,
            'DeleteTechniqueDefinition': DeleteTechniqueDefinitionCommand,
            'WashDevice': Wash,
            'WipeUserData': WipeUserData,
        }
        try:
            command = hydrate_object(type_hooks,
                                     available_commands[client_request['command']['type']],
                                     from_javascript(client_request['command']['payload']))
        except KeyError:
            logger.warning(f'Unknown command: {client_request["command"]}')
            return f'Unknown command: {client_request["command"]}', 400

        command_bus.handle(command)
        return to_message_response('OK'), 200

    return dispatch_command_request


def query_controller(query_bus: QueryBus, type_hooks: TypeHooks):
    def dispatch_query_request():
        client_request = request.json
        logger.info("Query was received: %s", client_request["query"])
        available_queries = {
            'GetAllTechniqueDefinitions': GetAllTechniqueDefinitionsQuery,
            'GetAllTechniques': GetAllTechniqueDefinitionsQuery,
            "GetApplicationContextErrorReport":
                GetApplicationContextErrorReport,
            'GetBackups': GetImportableBackupsQuery,
            'GetDeviceParameters': GetDeviceParametersQuery,
            'GetDeviceSettings': GetDeviceSettingsQuery,
            'GetDeviceStatus': GetDeviceStatus,
            'GetHistoricalData': GetHistoricalDataQuery,
            'GetLastNQualityControlMeasuresQuery':
                GetLastNQualityControlMeasuresQuery,
            'GetMyIP': ReadIpAddressQuery,
            'GetOEM': GetDeviceOemQuery,
            'GetOneTechniqueDefinition': GetOneTechniqueDefinitionQuery,
            'GetQualityControlMeasuresQuery': GetQualityControlMeasuresQuery,
            'GetRecentTechniques': GetRecentTechniques,
            'GetSoftwareUpgradeInformation':
                GetSoftwareUpgradeInformationQuery,
            'GetTechniqueParameters': GetTechniqueParametersQuery,
            'GetDeviceInformation': GetDeviceInformation,
            'IsUsbMountedQuery': IsUsbMountedQuery,
            'IsConnectedToInternetQuery': IsConnectedToInternetQuery,
            'GetFirmwareVersion': GetFWVersionQuery,
            'PhotometryStatusQuery': PhotometryStatusQuery,
            'CheckFirmwareVersion': CheckFirmwareVersionQuery,
        }
        try:
            query = hydrate_object(
                type_hooks, available_queries[client_request['query']['type']],
                from_javascript(client_request['query'].get('payload', {}))
            )
        except KeyError:
            logger.warning(f'Unknown query: {client_request["query"]}')
            return f'Unknown query: {client_request["query"]}', 400

        result = query_bus.handle(query)
        return to_javascript(result), 200

    return dispatch_query_request


def event_controller(event_bus: EventBus, type_hooks: TypeHooks):
    def dispatch_event_request():
        client_request = request.json
        logger.trace("Event from frontend was received: %s", client_request["event"])
        available_events = {
            "SUMPlaced": SUMPlaced,
            "SUMRemoved": SUMRemoved,
            "ErrorInContextOccurred": ErrorInContextOccurred,
        }
        try:
            event = hydrate_object(type_hooks,
                                   available_events[client_request['event']['type']],
                                   from_javascript(client_request['event'].get('payload', {})))
        except KeyError:
            logger.warning(f'Unknown event: {client_request["event"]}')
            return f'Unknown event: {client_request["event"]}', 400

        event_bus.publish(event)
        return to_message_response('OK'), 200

    return dispatch_event_request


def files_controller(filename):
    return send_from_directory(directory='/tmp/', path=filename)


@socketio_app.on('connect')
def test_connect():
    logger.debug(f'New connect! {request.sid}')
    emit('action', {'type': 'connect_response', 'data': 'Connected', 'count': 0})


@socketio_app.on('disconnect')
def test_disconnect():
    logger.debug(f'New disconnect! {request.sid}')


@socketio_app.on('action')
def test_message(message):
    logger.debug("Action received")
    emit('action', {'type': 'action_response', 'data': message['data'], 'count': 33})
