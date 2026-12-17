from dataclasses import dataclass
from enum import Enum

from common.cqrs.effects import Command, Event
from domain.cloud.send_report.case_id import CaseId
from domain.operation_id import OperationId


class SendReportTarget(Enum):
    USB = "Usb"
    CLOUD = "Cloud"


@dataclass(frozen=True)
class SendReport(Command):
    operation_id: OperationId
    case_id: CaseId
    target: SendReportTarget


@dataclass(frozen=True)
class ReportSent(Event):
    operation_id: OperationId


@dataclass(frozen=True)
class SendReportFailed(Event):
    operation_id: OperationId
    error_message: str


@dataclass(frozen=True)
class SendReportProgressed(Event):
    operation_id: OperationId
    progress: int
