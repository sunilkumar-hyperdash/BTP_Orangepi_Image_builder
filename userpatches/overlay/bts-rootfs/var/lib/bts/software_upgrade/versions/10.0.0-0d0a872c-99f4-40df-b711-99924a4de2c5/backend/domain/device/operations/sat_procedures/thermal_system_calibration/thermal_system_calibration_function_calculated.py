from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.operation_id import OperationId
from domain.math.straight_line import StraightLine


@dataclass(frozen=True)
class ThermalSystemCalibrationFunctionCalculated(Event):
    operation_id: OperationId
    straight_line: StraightLine

