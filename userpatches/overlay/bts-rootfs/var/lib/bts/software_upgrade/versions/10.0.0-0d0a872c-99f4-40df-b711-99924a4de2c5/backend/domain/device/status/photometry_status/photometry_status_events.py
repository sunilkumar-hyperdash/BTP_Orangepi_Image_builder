import uuid
from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.status.photometry_status import PhotometryStatus


@dataclass(frozen=True)
class PhotometryStatusReceivedEvent(Event):
    code_vcs_sha: str


@dataclass(frozen=True)
class PhotometryStatusReceivedTimeoutEvent(Event):
    timeout_seconds = 5
    key = uuid.uuid1()


@dataclass(frozen=True)
class PhotometryStatusPublisherEvent(Event):
    photometry_status: PhotometryStatus
