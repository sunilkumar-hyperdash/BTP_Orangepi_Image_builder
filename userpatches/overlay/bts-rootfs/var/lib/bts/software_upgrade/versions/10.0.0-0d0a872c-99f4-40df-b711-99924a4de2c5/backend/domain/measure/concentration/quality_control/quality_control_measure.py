from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured


@dataclass(frozen=True)
class QualityControlMeasure:
    concentration: Concentration
    sigma: float
    compliant: bool
    occurred_at: datetime
    procedure_id: ProcedureId
    quality_control_level: int
    quality_control_lot: Optional[str]
    success_lower_limit: Concentration
    success_upper_limit: Concentration
    success_average: Concentration
    technique_id: TechniqueId


def quality_control_measure_in(event: QualityControlMeasured) -> QualityControlMeasure:
    return QualityControlMeasure(
        concentration=event.concentration,
        sigma=event.sigma,
        compliant=event.compliant,
        occurred_at=event.occurred_at,
        procedure_id=event.procedure_id,
        quality_control_level=event.quality_control_level,
        quality_control_lot=event.quality_control_lot,
        success_lower_limit=event.success_lower_limit,
        success_upper_limit=event.success_upper_limit,
        success_average=event.success_average,
        technique_id=event.technique_id,
    )
