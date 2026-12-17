from datetime import datetime
from typing import List, Tuple

from injector import inject
from polypie import polymorphic

from adapter.input.controller.controllers import socketio_app
from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_handler import CommandHandler
from common.cqrs.effects import Effect
from common.cqrs.event_bus.domain.event_bus import EventBus
from domain.device_global_state import DeviceGlobalState
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer
from domain.software_upgrade.remote_versions_container import RemoteSoftwareVersionsContainer
from domain.software_upgrade.run_software_upgrade_post_actions import RunSoftwareUpgradePostActions
from domain.software_upgrade.software_upgrade_checker import SoftwareUpgradeChecker
from domain.software_upgrade.software_upgrade_done_event import SoftwareUpgradeDone
from domain.software_upgrade.software_upgrade_error_event import SoftwareUpgradeFailed
from domain.software_upgrade.software_upgrade_start_event import SoftwareUpgradeStarted
from domain.software_upgrade.upgrade_software_command import UpgradeSoftwareCommand

logger = get_logger(__name__)


class SoftwareUpgrader(CommandHandler):
    @inject
    def __init__(self,
                 event_bus: EventBus,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 remote_versions_container: RemoteSoftwareVersionsContainer,
                 software_upgrade_checker: SoftwareUpgradeChecker,
                 device_global_state: DeviceGlobalState):
        self.software_upgrade_checker = software_upgrade_checker
        self.__software_versions_container = software_versions_container
        self.remote_versions_container = remote_versions_container
        self.event_bus = event_bus
        self.device_global_state = device_global_state

    @polymorphic
    def execute(self, command: UpgradeSoftwareCommand):
        version_id = "not_fetched_yet"
        try:
            if self.device_global_state.is_upgrading_in_process():
                self.__notify('Another upgrade is in process. Aborting this one.')
                return None, []
            self.event_bus.publish([SoftwareUpgradeStarted(datetime=datetime.now().isoformat())])
            self.__notify('Starting software upgrade process...')
            upgrade_available, metadata = self.software_upgrade_checker.check_for_updates()
            if metadata is None:
                self.__notify('Unable to fetch metadata (no internet/usb drive detected)')
                return None, []
            if not metadata:
                self.__notify('Invalid device_tag metadata')
                return None, []
            version_id = metadata['id']
            self.__notify(f'Latest fetched version id: {version_id}')
            if not upgrade_available:
                self.__notify('Already up to date.')
                return None, []
            self.device_global_state.set_upgrading_in_process(upgrading=True)
            self.remote_versions_container.update_to_new_versions(version_id=version_id,
                                                                  url=metadata['url'],
                                                                  version_hash=metadata['sha256'])
            self.__notify('Upgrade installed.')
            self.device_global_state.set_upgrading_in_process(upgrading=False)
            self.event_bus.publish(
                [SoftwareUpgradeDone(version_id=str(version_id), datetime=datetime.now().isoformat())])
        except Exception as error:
            self.device_global_state.set_upgrading_in_process(upgrading=False)
            self.event_bus.publish(
                [SoftwareUpgradeFailed(version_id=str(version_id),
                                       datetime=datetime.now().isoformat(),
                                       error=error.__str__())])
        return None, []

    @polymorphic
    def execute(self, command: RunSoftwareUpgradePostActions) -> Tuple[None, List[Effect]]:
        version_id = self.__software_versions_container.get_current_version_id()
        try:
            if self.device_global_state.is_upgrading_in_process():
                self.__notify('Another upgrade is in process. Aborting this one.')
                return None, []
            self.device_global_state.set_upgrading_in_process(upgrading=True)
            self.event_bus.publish([SoftwareUpgradeStarted(datetime=datetime.now().isoformat())])
            self.__notify('Finishing software upgrade process...')
            self.remote_versions_container.run_post_actions(version_id=version_id)
            self.__notify('Upgrade installed.')
            self.event_bus.publish(
                [SoftwareUpgradeDone(version_id=str(version_id), datetime=datetime.now().isoformat())])
        except Exception as error:
            self.device_global_state.set_upgrading_in_process(upgrading=False)
            self.event_bus.publish(
                [SoftwareUpgradeFailed(version_id=str(version_id),
                                       datetime=datetime.now().isoformat(),
                                       error=error.__str__())])
        return None, []

    def __notify(self, message: str) -> None:
        socketio_app.emit('action', {'type': 'SOFTWARE_UPGRADE_OUTPUT', 'payload': message})
