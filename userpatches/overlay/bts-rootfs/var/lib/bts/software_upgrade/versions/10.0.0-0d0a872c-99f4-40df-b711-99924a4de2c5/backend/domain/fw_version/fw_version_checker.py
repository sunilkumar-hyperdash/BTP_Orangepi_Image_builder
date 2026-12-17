from enum import Enum
from typing import Tuple, List, Union, Dict

from injector import inject, singleton

from adapter.internal.device.client.device_client import DeviceClient
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.effects import Effect
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from domain.device.status.photometry_status.photometry_status_events import PhotometryStatusReceivedTimeoutEvent, \
    PhotometryStatusReceivedEvent
from domain.fw_version.check_fw_version_query import CheckFirmwareVersionQuery
from domain.fw_version.fw_version_checked_event import FirmwareVersionChecked
from domain.scheduled_events import schedule_get_photometry_status_timeout
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer


class FWVersionCheckerStages(Enum):
    INITIAL = 'FWVersionChecker.INITIAL'
    WAITING_FOR_STATUS = 'FWVersionChecker.WAITING_FOR_STATUS'


@singleton
class FWVersionChecker(QueryHandler):
    fw_version_stage: FWVersionCheckerStages

    @inject
    def __init__(self,
                 device_client: DeviceClient,
                 command_bus: CommandBus,
                 software_versions_container: LocalSoftwareVersionsContainer):
        self.device_client = device_client
        self.command_bus = command_bus
        self.software_versions_container = software_versions_container
        self.fw_version_stage = FWVersionCheckerStages.INITIAL
        self.current_version_fw_version = None
        self.photometry_timeout_key = None

    def execute(self, command: CheckFirmwareVersionQuery) -> Dict:
        if self.fw_version_stage != FWVersionCheckerStages.INITIAL:
            return {}
        self.fw_version_stage = FWVersionCheckerStages.WAITING_FOR_STATUS
        self.__get_current_version_fw_version()
        self.photometry_timeout_key = schedule_get_photometry_status_timeout(self.command_bus)
        self.device_client.device_status()
        return {}

    def __get_current_version_fw_version(self) -> None:
        self.current_version_fw_version = self.software_versions_container.get_current_version_firmware_commit_id()

    def handle(self, effect: Union[PhotometryStatusReceivedEvent, PhotometryStatusReceivedTimeoutEvent]) \
            -> Tuple[None, List[Effect]]:
        if self.fw_version_stage != FWVersionCheckerStages.WAITING_FOR_STATUS:
            return None, []

        self.fw_version_stage = FWVersionCheckerStages.INITIAL
        if isinstance(effect, PhotometryStatusReceivedEvent):
            return self._photometry_status_received(effect)
        if isinstance(effect, PhotometryStatusReceivedTimeoutEvent):
            return self._photometry_status_timed_out()
        raise AttributeError("Unknown effect in receiving photometer status in FWVersionChecker")

    def _photometry_status_received(self, effect: PhotometryStatusReceivedEvent) -> Tuple[None, List[Effect]]:
        has_to_update_firmware = False
        if effect.code_vcs_sha != self.current_version_fw_version:
            has_to_update_firmware = True

        events_to_publish = [
            CancelScheduledEvents(key=self.photometry_timeout_key),
            FirmwareVersionChecked(has_to_update=has_to_update_firmware)
        ]
        return None, events_to_publish

    @staticmethod
    def _photometry_status_timed_out() -> Tuple[None, List[Effect]]:
        return None, [FirmwareVersionChecked(has_to_update=False)]
