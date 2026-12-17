import logging
from threading import Lock

import eventlet

from domain.cloud.send_status.commands.send_cloud_device_status import SendCloudDeviceStatus
from domain.device.status.hardware_issue_detected import HardwareIssueDetected
from domain.device_global_state import DeviceGlobalState
from domain.scheduled_events import schedule_get_fw_version_timeout, schedule_software_upgrade_notifications

eventlet.monkey_patch()

from common.serial.serial import Serial
from common.tools.register_bus_handlers import register_domain_bus_handlers, register_api_bus_handlers
from domain.device.status.determine_device_status import gather_device_issues
import flask_cors
import flask_injector
from injector import Injector, SingletonScope
from werkzeug.exceptions import NotFound
from adapter.input.controller.controllers import photometer_api_app, socketio_app, \
    command_controller, query_controller, event_controller, files_controller
from adapter.input.controller.error_handler import handle_internal_error, handle_internal_error_by_logging
from adapter.internal.device.client.device_client import DeviceClient
from adapter.internal.device.client.fake_photometer import fake_photometer
from adapter.internal.device.listener.device_listener import device_listener
from adapter.output.logging.logger import get_logger
from apps.api.app.api_type_hooks import ApiTypeHooksFetcher
from apps.api.app.dependency_injection_modules import saga_repositories, DomainProviderModule, SQLiteModule, Core
from apps.api.app.tools import CustomJSONEncoder
from apps.api.config.photometer_config import PhotometerConfig
from apps.api.database import load_fixtures
from apps.api.ping import ping
from domain.device.status.device_ready_for_operation import DeviceReadyForOperation
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.cqrs.query_bus.domain.query_bus import QueryBus
from common.cqrs.sequential_bus.bus_runner import bts_platform_bus_runner
from common.cqrs.sequential_bus.sequential_bus import SequentialBus
from common.event_scheduler.scheduled_events_queue import ScheduledEventsQueue
from common.event_scheduler.scheduled_events_runner import event_scheduler_runner
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer

thread = None
thread_lock = Lock()
logger = get_logger(__name__)


def create_photometer_api_app(config: PhotometerConfig = PhotometerConfig(), injector=None):
    if injector is None:
        injector = Injector()
    injector.binder.bind(PhotometerConfig, config, scope=SingletonScope)
    photometer_api_app.config.update(config.__dict__ or {})
    flask_injector.FlaskInjector(app=photometer_api_app, injector=injector,
                                 modules=[Core, saga_repositories, DomainProviderModule, SQLiteModule])
    api_type_hooks = injector.get(ApiTypeHooksFetcher)()
    command_bus = injector.get(CommandBus)
    query_bus = injector.get(QueryBus)
    event_bus = injector.get(EventBus)
    photometer_api_app.add_url_rule('/commands', view_func=command_controller(command_bus,
                                                                              type_hooks=api_type_hooks),
                                    provide_automatic_options=None,
                                    methods=['POST'])
    photometer_api_app.add_url_rule('/queries', view_func=query_controller(query_bus,
                                                                           type_hooks=api_type_hooks),
                                    provide_automatic_options=None,
                                    methods=['POST'])
    photometer_api_app.add_url_rule('/events', view_func=event_controller(event_bus,
                                                                          type_hooks=api_type_hooks),
                                    provide_automatic_options=None,
                                    methods=['POST'])
    photometer_api_app.add_url_rule('/files/<filename>', view_func=files_controller,
                                    provide_automatic_options=None,
                                    methods=['GET'])
    photometer_api_app.add_url_rule('/ping', view_func=ping,
                                    provide_automatic_options=None,
                                    methods=['GET'])
    flask_cors.CORS(photometer_api_app, resources={r"/*": {"origins": "*"}})

    register_domain_bus_handlers(injector)
    register_api_bus_handlers(injector)

    photometer_api_app.register_error_handler(ValueError,
                                              lambda error: handle_internal_error(error, injector.get(EventBus), 400))
    photometer_api_app.register_error_handler(NotFound, lambda error: handle_internal_error_by_logging(error,
                                                                                                       injector.get(
                                                                                                           EventBus),
                                                                                                       404))
    photometer_api_app.register_error_handler(Exception,
                                              lambda error: handle_internal_error(error, injector.get(EventBus)))
    eventlet.spawn(device_listener, injector.get(DeviceClient), event_bus, api_type_hooks)
    eventlet.spawn(event_scheduler_runner,
                   injector.get(ScheduledEventsQueue),
                   event_bus,
                   injector.get(MonotonicClock))
    eventlet.spawn(bts_platform_bus_runner, injector.get(SequentialBus))

    if config.device_type == 'fake':
        eventlet.spawn(fake_photometer, config)

    photometer_api_app.json_encoder = CustomJSONEncoder
    return photometer_api_app


def main():
    logging.basicConfig(
        format='%(asctime)s %(levelname)s %(message)s',
        level=logging.INFO,
        datefmt='%Y-%m-%d %H:%M:%S')
    logger.setLevel(logging.INFO)
    logging.getLogger('socketio').setLevel(logging.ERROR)
    logging.getLogger('engineio').setLevel(logging.ERROR)

    config = PhotometerConfig.get_config()
    logger.info(f'API starting in {config.environment} environment')
    logger.warning(
        f'Using {config.device_type} device, path: {config.device_path}'
        if not config.fake_device_type() else
        f'Using {config.device_type} device'
    )

    injector = Injector()
    flask_app = create_photometer_api_app(config, injector)
    __load_fixtures_if_repositories_in_memory(config, injector)
    injector.get(LocalSoftwareVersionsContainer).initialize_dirs()
    device_client = injector.get(DeviceClient)
    device_global_state = injector.get(DeviceGlobalState)

    device_client.get_current_date_time()
    logger.info('Setting date time from device...')

    schedule_get_fw_version_timeout(injector.get(CommandBus))
    device_client.get_fw_version()
    logger.info('Setting FW version from device...')

    announce_device_status(injector)
    logger.info(f'API listening on: {config.host}:{config.port}')

    schedule_software_upgrade_notifications(injector.get(CommandBus))

    temperature_stabilization_time_in_seconds = 10 if config.device_type == 'fake' else 420
    injector.get(CommandBus).handle(SetSampleTemperature(
        temperature=Temperature(37), temperature_stabilization_time=temperature_stabilization_time_in_seconds)
    )

    if config.device_type != 'fake':
        injector.get(CommandBus).handle(SendCloudDeviceStatus())
    socketio_app.run(
        flask_app, host=config.host, port=config.port, debug=config.debug
    )

def announce_device_status(injector):
    device_issues = gather_device_issues(injector.get(Serial))
    if device_issues:
        logger.warning(f"Device not ready for operation: {device_issues}")
        injector.get(EventBus).publish([HardwareIssueDetected(device_issues)])
    else:
        logger.info("Device ready for operation")
        injector.get(EventBus).publish([DeviceReadyForOperation()])


def __load_fixtures_if_repositories_in_memory(config: PhotometerConfig,
                                              injector: Injector):
    if config.in_memory_repositories():
        load_fixtures(injector)


if __name__ == '__main__':
    main()
