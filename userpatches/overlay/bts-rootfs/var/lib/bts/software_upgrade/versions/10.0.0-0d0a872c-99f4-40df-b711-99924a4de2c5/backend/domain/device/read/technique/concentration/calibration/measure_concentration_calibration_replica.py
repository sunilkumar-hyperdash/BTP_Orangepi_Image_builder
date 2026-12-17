from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class MeasureConcentrationCalibrationReplica(Command):
    technique_id: TechniqueId
    reading_id: ReadingId
    procedure_id: ProcedureId
    calibration_point: int
