from injector import Injector

from common.cqrs.query_bus.domain.query_bus import QueryBus
from common.cqrs.query_bus.infrastructure.local_query_handler import  \
    build_local_query_handler
from common.ip.domain.query import ReadIpAddressQuery
from common.ip.domain.service import IpAddressReader
from domain.application.context_error_reporting.\
    application_context_error_report_getter import \
    ApplicationContextErrorReportGetter
from domain.application.context_error_reporting.\
    get_application_context_error_report import \
    GetApplicationContextErrorReport
from domain.application.data.backup.importable_backups_getter import \
    ImportableBackupsGetter
from domain.application.states.current_internal_states_getter import \
    CurrentInternalStatesGetter
from domain.application.states.get_current_internal_states import \
    GetCurrentInternalStates
from domain.cloud.internet_status.is_connected_to_internet_query import \
    IsConnectedToInternetQuery
from domain.cloud.internet_status.is_connected_to_internet_query_handler \
    import IsConnectedToInternetQueryHandler
from domain.device.information.device_information_getter import \
    DeviceInformationGetter
from domain.device.information.device_oem_getter import DeviceOemGetter
from domain.device.information.get_device_information import \
    GetDeviceInformation
from domain.device.information.get_device_oem_query import GetDeviceOemQuery
from domain.device.operations.recent_techniques.get_recent_techniques import \
    GetRecentTechniques
from domain.device.operations.recent_techniques.recent_techniques_getter \
    import RecentTechniquesGetter
from domain.device.operations.usb.is_usb_mounted_query import IsUsbMountedQuery
from domain.device.operations.usb.is_usb_mounted_query_handler import \
    IsUsbMountedQueryHandler
from domain.device.parameters.device_parameters_getter import \
    DeviceParametersGetter
from domain.device.parameters.get_device_parameters import \
    GetDeviceParametersQuery
from domain.device.read.technique.concentration.technique.\
    technique_definition.queries import GetOneTechniqueDefinitionQuery, \
    GetAllTechniqueDefinitionsQuery
from domain.device.read.technique.concentration.technique.\
    technique_definition.services import \
    OneTechniqueDefinitionsGetter, AllTechniqueDefinitionsGetter
from domain.device.read.technique.concentration.technique.\
    technique_parameters.get_technique_parameters_query import \
    GetTechniqueParametersQuery
from domain.device.read.technique.concentration.technique.\
    technique_parameters.technique_parameters_getter import \
    TechniqueParametersGetter
from domain.device.settings.device_settings_getter import DeviceSettingsGetter
from domain.device.settings.get_device_settings import GetDeviceSettingsQuery
from domain.device.status.device_status_getter import DeviceStatusGetter
from domain.device.status.get_device_status import GetDeviceStatus
from domain.device.status.photometry_status.photometry_status_handler import PhotometryStatusQueryHandler
from domain.device.status.photometry_status.photometry_status_queries import PhotometryStatusQuery
from domain.fw_version.check_fw_version_query import CheckFirmwareVersionQuery
from domain.fw_version.fw_version_checker import FWVersionChecker
from domain.measure.concentration.historical_data.get_historical_data import \
    GetHistoricalDataQuery
from domain.measure.concentration.historical_data.query_historical_data \
    import HistoricalDataGetter
from domain.measure.concentration.quality_control.queries import \
    GetQualityControlMeasuresQuery, GetLastNQualityControlMeasuresQuery
from domain.measure.concentration.quality_control.\
    query_last_n_quality_control_measured_by_technique_id import \
    QueryLastNQualityControlMeasuresByTechniqueId
from domain.measure.concentration.quality_control.\
    query_quality_control_measured_by_technique_id import \
    QueryQualityControlMeasuredByTechniqueId
from domain.software_upgrade.get_software_upgrade_information_query \
    import GetSoftwareUpgradeInformationQuery
from domain.software_upgrade.software_upgrade_information_getter import \
    SoftwareUpgradeInformationGetter
from domain.application.data.backup.get_importable_backups import \
    GetImportableBackupsQuery
from domain.fw_version.fw_version_query import GetFWVersionQuery
from domain.fw_version.fw_version_getter import FWVersionGetter

QUERY_CLS__SERVICE_CLS = {
    ReadIpAddressQuery: IpAddressReader,
    GetQualityControlMeasuresQuery: QueryQualityControlMeasuredByTechniqueId,
    GetLastNQualityControlMeasuresQuery:
        QueryLastNQualityControlMeasuresByTechniqueId,
    GetOneTechniqueDefinitionQuery: OneTechniqueDefinitionsGetter,
    GetAllTechniqueDefinitionsQuery: AllTechniqueDefinitionsGetter,
    GetDeviceOemQuery: DeviceOemGetter,
    GetDeviceInformation: DeviceInformationGetter,
    GetDeviceParametersQuery: DeviceParametersGetter,
    GetDeviceSettingsQuery: DeviceSettingsGetter,
    GetHistoricalDataQuery: HistoricalDataGetter,
    GetRecentTechniques: RecentTechniquesGetter,
    GetSoftwareUpgradeInformationQuery: SoftwareUpgradeInformationGetter,
    GetTechniqueParametersQuery: TechniqueParametersGetter,
    IsUsbMountedQuery: IsUsbMountedQueryHandler,
    GetCurrentInternalStates: CurrentInternalStatesGetter,
    GetDeviceStatus: DeviceStatusGetter,
    IsConnectedToInternetQuery: IsConnectedToInternetQueryHandler,
    GetApplicationContextErrorReport: ApplicationContextErrorReportGetter,
    GetImportableBackupsQuery: ImportableBackupsGetter,
    GetFWVersionQuery: FWVersionGetter,
    PhotometryStatusQuery: PhotometryStatusQueryHandler,
    CheckFirmwareVersionQuery: FWVersionChecker
}


def query_handlers(injector: Injector, query_bus: QueryBus):
    for query_cls, service_cls in QUERY_CLS__SERVICE_CLS.items():
        query_bus.register(
            **build_local_query_handler(injector, query_cls, service_cls)
        )
