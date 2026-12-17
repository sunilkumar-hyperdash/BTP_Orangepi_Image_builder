from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.operation_id import OperationId


@dataclass(frozen=True)
class SetRawHighThermalSystemCalibrationValue(Command):
    operation_id: OperationId
    raw_high: Temperature
