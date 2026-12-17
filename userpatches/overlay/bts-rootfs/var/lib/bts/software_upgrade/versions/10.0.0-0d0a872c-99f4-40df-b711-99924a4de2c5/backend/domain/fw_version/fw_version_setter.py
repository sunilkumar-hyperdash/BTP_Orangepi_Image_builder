from injector import inject
from typing import Optional, Union, Tuple

from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from domain.fw_version.current_fw_version_fetched_event import CurrentFWVersionFetchedEvent
from domain.fw_version.current_fw_version_fetched_timeout_event import CurrentFWVersionFetchedTimeoutEvent
from domain.fw_version.fw_version import FWVersion
from domain.fw_version.fw_version_repository import FWVersionRepository


def are_different_fw_versions(fw_version_1: Optional[FWVersion],
                              fw_version_2: Optional[FWVersion]) -> bool:
    if fw_version_1:
        version_1 = fw_version_1.version
    else:
        version_1 = None
    if fw_version_2:
        version_2 = fw_version_2.version
    else:
        version_2 = None

    return version_1 != version_2


class FWVersionSetter:
    @inject
    def __init__(self, repository: FWVersionRepository):
        self.version = None
        self.repository = repository

    def set_version(self, effect: Union[CurrentFWVersionFetchedEvent, CurrentFWVersionFetchedTimeoutEvent]):
        self.version = effect.version
        last_record = self.repository.get_last_record()
        self.repository.save_if_condition(
            new_record=FWVersion(self.version),
            condition=are_different_fw_versions,
            condition_args=[FWVersion(self.version), last_record]
        )

    def handle(self, effect: CurrentFWVersionFetchedEvent) -> Tuple:
        self.set_version(effect)
        return None, [
            CancelScheduledEvents(key=CurrentFWVersionFetchedTimeoutEvent.key)
        ]


class FWVersionSetterTimeout(FWVersionSetter):
    def handle(self, effect: CurrentFWVersionFetchedTimeoutEvent) -> None:
        self.set_version(effect)
        return None
