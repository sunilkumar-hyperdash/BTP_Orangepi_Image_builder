from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.notification.notification_id import NotificationId


@dataclass(frozen=True)
class SoftwareUpgradeAvailableNotification(Event):
    id: NotificationId
    title: str
    text: str
