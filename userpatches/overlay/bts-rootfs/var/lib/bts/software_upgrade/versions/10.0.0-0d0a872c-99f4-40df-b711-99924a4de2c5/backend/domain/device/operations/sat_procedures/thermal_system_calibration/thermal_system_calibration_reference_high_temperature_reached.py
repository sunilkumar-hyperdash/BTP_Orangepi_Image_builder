from dataclasses import dataclass

from common.cqrs.effects import Event
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ThermalSystemCalibrationReferenceHighTemperatureReached(Event):
    operation_id: OperationId
    reference_high: Temperature
