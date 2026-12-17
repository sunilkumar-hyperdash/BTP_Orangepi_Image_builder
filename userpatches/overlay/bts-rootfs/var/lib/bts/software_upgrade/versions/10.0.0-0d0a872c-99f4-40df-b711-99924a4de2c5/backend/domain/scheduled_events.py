import uuid
from uuid import UUID

from common.cqrs.command_bus.domain.command_bus import CommandBus
from common.event_scheduler.schedule_event import ScheduleEvent

from domain.device.status.photometry_status.photometry_status_events import PhotometryStatusReceivedTimeoutEvent
from domain.fw_version.current_fw_version_fetched_timeout_event import CurrentFWVersionFetchedTimeoutEvent
from domain.software_upgrade.software_upgrade_time_between_checks_expired import SoftwareUpgradeTimeBetweenChecksExpired


def schedule_software_upgrade_notifications(command_bus: CommandBus):
    command_bus.handle(
        ScheduleEvent(
            event=SoftwareUpgradeTimeBetweenChecksExpired(),
            seconds_later=10,
            key=uuid.uuid4().__str__()
        )
    )


def schedule_get_fw_version_timeout(command_bus: CommandBus):
    timeout_event = CurrentFWVersionFetchedTimeoutEvent()
    command_bus.handle(
        ScheduleEvent(
            event=timeout_event,
            seconds_later=timeout_event.timeout_seconds,
            key=timeout_event.key
        )
    )


def schedule_get_photometry_status_timeout(command_bus: CommandBus) -> UUID:
    photometry_status_timeout_event = PhotometryStatusReceivedTimeoutEvent()
    command_bus.handle(
        ScheduleEvent(
            event=photometry_status_timeout_event,
            seconds_later=photometry_status_timeout_event.timeout_seconds,
            key=photometry_status_timeout_event.key
        )
    )
    return photometry_status_timeout_event.key
