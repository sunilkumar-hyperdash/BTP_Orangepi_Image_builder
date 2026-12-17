import sqlite3
from functools import partial
from sqlite3 import Connection

from injector import SingletonScope, Binder, Module, provider, singleton, Injector

from adapter.input.device_information_provider.fake_device_information_provider import FakeDeviceInformationProvider
from adapter.input.device_information_provider.filesystem_device_information_provider import \
    FilesystemDeviceInformationProvider
from adapter.input.url_fetcher.fake_url_fetcher import FakeURLFetcher
from adapter.input.url_fetcher.real_url_fetcher import RealURLFetcher
from adapter.internal.device.client.device_client import DeviceClient
from adapter.internal.device.client.serial.FakeSerial import FakeSerial
from adapter.internal.device.client.serial.RealSerial import RealSerial
from adapter.local_software_versions_container.fake_local_software_versions_container import \
    FakeLocalSoftwareVersionsContainer
from adapter.local_software_versions_container.real_local_software_versions_container import \
    RealLocalSoftwareVersionsContainer
from adapter.output.database_opertations.database_operations import DatabaseOperations
from adapter.output.database_opertations.database_operations_inmemory import DatabaseOperationsInMemory
from adapter.output.database_opertations.database_operations_sqlite import DatabaseOperationsSQLite
from adapter.output.logging.logger import get_logger
from adapter.output.printer.fake_printer_device import FakePrinterDevice
from adapter.output.printer.real_printer_device import RealPrinterDevice
from adapter.output.repositories.context_error_report_repository_in_memory import ContextErrorReportRepositoryInMemory
from adapter.output.repositories.device_parameters_repository_in_memory import DeviceParametersRepositoryInMemory
from adapter.output.repositories.device_parameters_repository_sqlite import DeviceParametersRepositorySQLite
from adapter.output.repositories.device_settings_repository_in_memory import DeviceSettingsRepositoryInMemory
from adapter.output.repositories.device_settings_repository_sqlite import DeviceSettingsRepositorySQLite
from adapter.output.repositories.device_status_repository_in_memory import DeviceStatusRepositoryInMemory
from adapter.output.repositories.fw_version_repository_in_memory import \
    FakeFWVersionRepository
from adapter.output.repositories.fw_version_repository_sqlite import \
    FWVersionRepositorySQLite
from adapter.output.repositories.historical_data_repository_in_memory import HistoricalDataRepositoryInMemory
from adapter.output.repositories.historical_data_repository_sqlite import HistoricalDataRepositorySQLite
from adapter.output.repositories.quality_control_measure_repository_in_memory import \
    QualityControlMeasureRepositoryInMemory
from adapter.output.repositories.quality_control_measure_repository_sqlite import \
    QualityControlMeasureRepositorySQLite
from adapter.output.repositories.recent_techniques_repository_in_memory import RecentTechniquesRepositoryInMemory
from adapter.output.repositories.recent_techniques_repository_sqlite import RecentTechniquesRepositorySQLite
from adapter.output.repositories.technique_definitions_repository_in_memory import \
    TechniqueDefinitionsRepositoryInMemory
from adapter.output.repositories.technique_definitions_repository_sqlite import TechniqueDefinitionsRepositorySQLite
from adapter.output.repositories.technique_parameters_repository_in_memory import \
    TechniqueParametersRepositoryInMemory
from adapter.output.repositories.technique_parameters_repository_sqlite import TechniqueParametersRepositorySQLite
from adapter.output.system.fake_system import FakeSystem
from adapter.output.system.linux_system import LinuxSystem
from apps.api.app.api_type_hooks import ApiTypeHooksFetcher
from apps.api.app.tools import FromUntypedDict
from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.command_bus.infrastructure.command_bus_facade import CommandBusFacade
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.event_bus.infrastructure.event_bus_facade import EventBusFacade
from common.cqrs.query_bus.domain.query_bus import QueryBus
from common.cqrs.query_bus.infrastructure.local_synchronous_query_bus import LocalSynchronousQueryBus
from common.cqrs.sagas.infrastructure.saga_states_repository_in_memory import SagaStatesRepositoryInMemory
from common.cqrs.sagas.saga_states_repository import SagaStatesRepository
from common.cqrs.sequential_bus.hooks.effect_store_hook import StoreEffectsHook
from common.cqrs.sequential_bus.hooks.logging_bus_hook import LoggingBusHook
from common.cqrs.sequential_bus.sequential_bus import SequentialBus
from common.effect_store.effect_store import EffectStore
from common.event_scheduler.scheduled_events_queue import ScheduledEventsQueue
from common.http.http_client import HttpClient
from common.http.real_http_client import RealHttpClient
from common.ip.domain.get_ip import GetIP
from common.ip.infrastructure.real_get_ip import RealGetIP
from common.reset_to_factory_defaults.domain.reseter_to_factory_defaults import ReseterToFactoryDefaults
from common.reset_to_factory_defaults.infrastructure.fake_reseter_to_factory_defaults import \
    FakeReseterToFactoryDefaults
from common.reset_to_factory_defaults.infrastructure.real_reseter_to_factory_defaults import \
    RealReseterToFactoryDefaults
from common.serial.serial import Serial
from common.time.clock.domain.clock import Clock
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock
from common.time.clock.infrastructure.real_clock import RealClock
from domain.application.context_error_reporting.context_error_report_repository import ContextErrorReportRepository
from domain.device.information.device_information import DeviceInformation
from domain.device.read.technique.baseline.calibrator.calibrate_to_variable_counts import CalibrateToVariableCounts
from domain.fw_version.fw_version_repository import \
    FWVersionRepository
from domain.device.operations.recent_techniques.recent_techniques_repository import RecentTechniquesRepository
from domain.device.parameters.device_parameters import default_device_parameters
from domain.device.parameters.parameters_repository import DeviceParametersRepository
from domain.device.read.technique.baseline.calibrator.always_calibrated import AlwaysCalibrated
from domain.device.read.technique.baseline.calibrator.calibrator import Calibrator
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository
from domain.device.settings.settings_repository import DeviceSettingsRepository
from domain.device.status.device_status import DeviceStatus
from domain.device.status.device_status_repository import DeviceStatusRepository
from domain.device.system.file_system.file_system import FileSystem
from domain.device.system.system import System
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository
from domain.printing.printer_device import PrinterDevice
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer
from domain.url_fetcher.url_fetcher import URLFetcher

logger = get_logger(__name__)


class Core(Module):
    @provider
    @singleton
    def provide_sequential_bus(self, injector: Injector) -> SequentialBus:
        sequential_bus = SequentialBus(builder=injector.get)
        sequential_bus.register_hook(LoggingBusHook)
        sequential_bus.register_hook(StoreEffectsHook)
        return sequential_bus

    @provider
    @singleton
    def provide_command_bus(self, sequential_bus: SequentialBus) -> CommandBus:
        return CommandBusFacade(sequential_bus=sequential_bus)

    @provider
    @singleton
    def provide_query_bus(self) -> QueryBus:
        return LocalSynchronousQueryBus()

    @provider
    @singleton
    def provide_event_bus(self, sequential_bus: SequentialBus) -> EventBus:
        return EventBusFacade(sequential_bus=sequential_bus)

    @provider
    @singleton
    def provide_get_ip(self, config: PhotometerConfig) -> GetIP:
        if config.fake_device_type():
            from common.ip.infrastructure.fake_get_ip import FakeGetIP
            return FakeGetIP()
        else:
            return RealGetIP()

    @provider
    @singleton
    def provide_clock(self, config: PhotometerConfig) -> Clock:
        if config.is_running_tests:
            from common.time.clock.infrastructure.fake_clock import FakeClock
            return FakeClock()
        elif config.fake_device_type():
            from common.time.clock.infrastructure.fake_clock import FakeClock
            return FakeClock()
        else:
            return RealClock()

    @provider
    @singleton
    def provide_monotonic_clock(self, config: PhotometerConfig) -> MonotonicClock:
        if config.fake_device_type():
            return MonotonicClock()
        else:
            return MonotonicClock()

    @provider
    @singleton
    def provide_http_client(self, config: PhotometerConfig) -> HttpClient:
        if config.is_running_tests:
            from test.common.http.fake_http_client import FakeHttpClient
            return FakeHttpClient()
        else:
            return RealHttpClient()

    @provider
    @singleton
    def provide_effect_store(self, config: PhotometerConfig, clock: Clock) -> EffectStore:
        capacity = None if config.fake_device_type() else 2000
        return EffectStore(max_len=capacity, clock=clock, config=config)


def saga_repositories(binder: Binder):
    binder.bind(SagaStatesRepository, SagaStatesRepositoryInMemory(), scope=SingletonScope)


class SQLiteModule(Module):
    @provider
    @singleton
    def provide_connection(self, config: PhotometerConfig) -> Connection:
        return sqlite3.connect(config.database_url, uri=True, detect_types=sqlite3.PARSE_DECLTYPES)


class DomainProviderModule(Module):
    @provider
    @singleton
    def provide_type_hooks_fetcher(self) -> ApiTypeHooksFetcher:
        return ApiTypeHooksFetcher()

    @provider
    @singleton
    def provide_from_untyped_dict(self, type_hooks_fetcher: ApiTypeHooksFetcher) -> FromUntypedDict:
        from apps.api.app.tools import from_untyped_dict
        return partial(from_untyped_dict, type_hooks_fetcher())

    @provider
    @singleton
    def provide_device_parameters_repository(self,
                                             connection: Connection,
                                             from_untyped_dict: FromUntypedDict,
                                             config: PhotometerConfig) -> DeviceParametersRepository:
        if config.in_memory_repositories():
            return DeviceParametersRepositoryInMemory(default_device_parameters(config))
        else:
            return DeviceParametersRepositorySQLite(connection=connection,
                                                    from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_file_system(self, config: PhotometerConfig) -> FileSystem:
        if config.is_running_tests:
            from domain.device.system.file_system.virtual_file_system import VirtualFileSystem
            return VirtualFileSystem()
        else:
            from domain.device.system.file_system.os_file_system import OsFileSystem
            return OsFileSystem()

    @provider
    @singleton
    def provide_serial(self, config: PhotometerConfig) -> Serial:
        if config.fake_device_type():
            return FakeSerial(endpoint='API', should_block=not config.is_running_tests)
        elif config.device_type == 'real' and config.device_path != '':
            return RealSerial(serial_path=config.device_path, timeout=10)
        else:
            raise Exception(f'Invalid device config! {config}')

    @provider
    @singleton
    def provide_device(self, serial: Serial) -> DeviceClient:
        return DeviceClient(serial)

    @provider
    @singleton
    def provide_shutter_down(self, config: PhotometerConfig) -> System:
        if config.fake_system():
            system = FakeSystem()
            system.is_mounted = True
            return system
        else:
            return LinuxSystem()

    @provider
    @singleton
    def provide_technique_definitions_repository(self,
                                                 connection: Connection,
                                                 from_untyped_dict: FromUntypedDict,
                                                 config: PhotometerConfig) -> TechniqueDefinitionsRepository:
        if config.in_memory_repositories():
            logger.debug('Using TechniqueDefinitionsRepositoryInMemory')
            return TechniqueDefinitionsRepositoryInMemory()
        else:
            logger.debug('Using TechniqueDefinitionsRepositorySQLite')
            return TechniqueDefinitionsRepositorySQLite(connection=connection,
                                                        from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_technique_parameters_repository(self,
                                                connection: Connection,
                                                from_untyped_dict: FromUntypedDict,
                                                config: PhotometerConfig) -> TechniqueParametersRepository:
        if config.in_memory_repositories():
            logger.debug('Using  TechniqueParametersRepositoryInMemory')
            return TechniqueParametersRepositoryInMemory()
        else:
            logger.debug('Using TechniqueParametersRepositorySQLite')
            return TechniqueParametersRepositorySQLite(connection=connection,
                                                       from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_database_operations(self,
                                    connection: Connection,
                                    config: PhotometerConfig) -> DatabaseOperations:
        if config.in_memory_repositories():
            logger.debug('Using  DatabaseOperationsInMemory')
            return DatabaseOperationsInMemory()
        else:
            logger.debug('Using DatabaseOperationsSQLite')
            return DatabaseOperationsSQLite(connection=connection)

    @provider
    @singleton
    def provide_historical_data_repository(self,
                                           connection: Connection,
                                           config: PhotometerConfig) -> HistoricalDataRepository:
        if config.in_memory_repositories():
            logger.debug('Using HistoricalDataRepositoryInMemory')
            return HistoricalDataRepositoryInMemory()
        else:
            return HistoricalDataRepositorySQLite(connection=connection)

    @provider
    @singleton
    def provide_url_fetcher(self,
                            config: PhotometerConfig) -> URLFetcher:
        if config.fake_url_fetcher():
            logger.debug('Building FakeURLFetcher')
            fetcher = FakeURLFetcher()
            with open('apps/api/config/local/versions.json') as json_file:
                fetcher.expected_fetch_data_result = json_file.read()
            return fetcher
        else:
            return RealURLFetcher()

    @provider
    @singleton
    def provide_quality_control_measure_repository(self,
                                                   connection: Connection,
                                                   from_untyped_dict: FromUntypedDict,
                                                   config: PhotometerConfig) -> QualityControlMeasureRepository:
        if config.in_memory_repositories():
            logger.debug('Using QualityControlMeasureRepositoryInMemory')
            return QualityControlMeasureRepositoryInMemory()
        else:
            logger.debug('Using  QualityControlMeasureRepositorySQLite')
            return QualityControlMeasureRepositorySQLite(connection=connection,
                                                         from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_context_error_report_repository(self) -> ContextErrorReportRepository:
        return ContextErrorReportRepositoryInMemory()

    @provider
    @singleton
    def provide_local_versions_container(self,
                                         config: PhotometerConfig) -> LocalSoftwareVersionsContainer:
        if config.fake_local_software_version_container():
            logger.debug('Building FakeLocalSoftwareVersionsContainer')
            return FakeLocalSoftwareVersionsContainer(config)
        else:
            return RealLocalSoftwareVersionsContainer(config)

    @provider
    @singleton
    def provide_reseter_to_factory_defaults(self,
                                            injector: Injector,
                                            connection: Connection,
                                            config: PhotometerConfig) -> ReseterToFactoryDefaults:
        if config.fake_reseter_to_factory_defaults():
            return FakeReseterToFactoryDefaults()
        else:
            return RealReseterToFactoryDefaults(injector,
                                                config,
                                                connection)

    @provider
    @singleton
    def provide_calibrator(self, config: PhotometerConfig) -> Calibrator:
        if config.fake_device_type():
            return AlwaysCalibrated()
        else:
            return CalibrateToVariableCounts()

    @provider
    @singleton
    def provide_scheduled_events_queue(self, clock: MonotonicClock) -> ScheduledEventsQueue:
        return ScheduledEventsQueue(clock)

    @provider
    @singleton
    def provide_printer_device(self, config: PhotometerConfig) -> PrinterDevice:
        if config.fake_printer_type():
            return FakePrinterDevice()
        else:
            return RealPrinterDevice(config.printer_path)

    @provider
    @singleton
    def provide_device_settings_repository(self,
                                           connection: Connection,
                                           from_untyped_dict: FromUntypedDict,
                                           config: PhotometerConfig) -> DeviceSettingsRepository:
        if config.in_memory_repositories():
            logger.debug('Using  DeviceSettingsRepositoryInMemory')
            return DeviceSettingsRepositoryInMemory()
        else:
            logger.debug('Using  DeviceSettingsRepositorySQLite')
            return DeviceSettingsRepositorySQLite(connection=connection,
                                                  from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_device_status_repository(self) -> DeviceStatusRepository:
        logger.debug('Using  DeviceStatusRepositoryInMemory')
        return DeviceStatusRepositoryInMemory(DeviceStatus(ready=False, issues=[]))

    @provider
    @singleton
    def provide_recent_techniques_repository(self,
                                             connection: Connection,
                                             from_untyped_dict: FromUntypedDict,
                                             config: PhotometerConfig) -> RecentTechniquesRepository:
        if config.in_memory_repositories():
            logger.debug('Using  RecentTechniquesRepositoryInMemory')
            return RecentTechniquesRepositoryInMemory()
        else:
            logger.debug('Using  RecentTechniquesRepositorySQLite')
            return RecentTechniquesRepositorySQLite(connection=connection,
                                                    from_untyped_dict=from_untyped_dict)

    @provider
    @singleton
    def provide_device_information(self, config: PhotometerConfig) -> DeviceInformation:
        if config.fake_device_type():
            logger.debug('Using FakeDeviceInformationProvider')
            return FakeDeviceInformationProvider().provide()
        else:
            logger.debug('Using FilesystemDeviceInformationProvider')
            return FilesystemDeviceInformationProvider(config.device_state_path).provide()

    @provider
    @singleton
    def provide_fw_version_repository(self,  connection: Connection,
                                      from_untyped_dict: FromUntypedDict,
                                      config: PhotometerConfig) -> \
            FWVersionRepository:
        if config.in_memory_repositories():
            logger.debug('Using  FakeFWVersionRepository')
            return FakeFWVersionRepository()
        else:
            logger.debug('Using  FWVersionRepositorySQLite')
            return FWVersionRepositorySQLite(
                connection=connection, from_untyped_dict=from_untyped_dict)
