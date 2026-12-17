from injector import inject
from polypie import polymorphic

from common.cqrs.event_bus.domain.event_bus import EventBus
from domain.notification.notification_id import NotificationId
from domain.notification.software_upgrade_available_notification import SoftwareUpgradeAvailableNotification
from domain.software_upgrade.software_upgrade_available import SoftwareUpgradeAvailable


class Notifier:
    @inject
    def __init__(self, event_bus: EventBus):
        self.__event_bus = event_bus

    @polymorphic
    def handle(self, _: SoftwareUpgradeAvailable):
        self.__event_bus.publish([
            SoftwareUpgradeAvailableNotification(
                NotificationId(),
                "Upgrade available",
                "There's a new version available. Upgrade now to have an updated system with the latest improvements."
            )
        ])
