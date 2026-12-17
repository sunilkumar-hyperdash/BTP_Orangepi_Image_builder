from dataclasses import dataclass, field

from typing import Optional

from common.cqrs.effects import Command
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class MeasureConcentrationCalibration(Command):
    technique_id: TechniqueId
    reading_id: ReadingId
    procedure_id: ProcedureId
    calibration_point: int
    operator_id: Optional[OperatorId] = field(default=None)
