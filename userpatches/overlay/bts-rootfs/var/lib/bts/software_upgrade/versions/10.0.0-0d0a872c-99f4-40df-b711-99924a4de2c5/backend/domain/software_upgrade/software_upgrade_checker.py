import uuid
from typing import Tuple

from injector import inject
from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.cqrs.event_bus.domain.event_bus import EventBus
from common.event_scheduler.schedule_event import ScheduleEvent
from common.time.clock.domain.clock import Clock
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer
from domain.software_upgrade.remote_versions_container import RemoteSoftwareVersionsContainer
from domain.software_upgrade.software_upgrade_available import SoftwareUpgradeAvailable
from domain.software_upgrade.software_upgrade_time_between_checks_expired import SoftwareUpgradeTimeBetweenChecksExpired
from domain.url_fetcher.url_fetcher import FetchDataError

logger = get_logger(__name__)


class SoftwareUpgradeChecker:
    @inject
    def __init__(self,
                 event_bus: EventBus,
                 command_bus: CommandBus,
                 clock: Clock,
                 remote_versions_container: RemoteSoftwareVersionsContainer,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 check_new_version_available_every_x_hours: int):
        self.__software_versions_container = software_versions_container
        self.__remote_versions_container = remote_versions_container
        self.__event_bus = event_bus
        self.__command_bus = command_bus
        self.__clock = clock
        self.__check_new_version_available_every_x_hours = check_new_version_available_every_x_hours if check_new_version_available_every_x_hours != 0 else 60 * 60 * 4

    def check_for_updates(self) -> Tuple[bool, dict]:
        try:
            metadata = self.__remote_versions_container.download_metadata()
        except FetchDataError as e:
            if "SSL certificate problem: certificate is not yet valid" in e.__str__():
                logger.error(e)
                metadata = None
            else:
                raise e
        return metadata is not None and \
               metadata['id'] not in self.__software_versions_container.get_local_installed_versions(), \
               metadata

    @polymorphic
    def handle(self, _: SoftwareUpgradeTimeBetweenChecksExpired):
        upgrade_available, metadata = self.check_for_updates()
        if upgrade_available:
            self.__event_bus.publish([SoftwareUpgradeAvailable(metadata['id'])])
        self.__command_bus.handle(
            ScheduleEvent(
                event=SoftwareUpgradeTimeBetweenChecksExpired(),
                seconds_later=self.__check_new_version_available_every_x_hours,
                key=uuid.uuid4().__str__()
            )
        )
