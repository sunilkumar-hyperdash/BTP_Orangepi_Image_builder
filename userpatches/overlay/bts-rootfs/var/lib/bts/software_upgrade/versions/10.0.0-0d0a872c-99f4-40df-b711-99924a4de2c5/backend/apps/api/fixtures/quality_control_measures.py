from datetime import datetime, timedelta
from random import uniform
from typing import List

from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.concentration import Concentration, sigma, average
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, \
    QualityControlPoint
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure


def quality_control_measures_fixture(technique_definitions_repository: TechniqueDefinitionsRepository) -> List[
    QualityControlMeasure]:
    quality_control_measures = []
    [quality_control_measures.extend(create_some_qc_fixtures_for(technique.id, technique.quality_control_definition))
     for technique in technique_definitions_repository.all()]

    return quality_control_measures


def create_some_qc_fixtures_for(technique_id: TechniqueId, quality_contol_definition: List[QualityControlPoint]):
    quality_control_measures = []
    for days_ago in [90, 80, 50, 30, 10, 5]:
        for level in range(0, 2):
            if uniform(0, 1) > 0.1:
                upper_limit = quality_contol_definition[level].success_upper_limit
                lower_limit = quality_contol_definition[level].success_lower_limit
                concentration = Concentration(uniform(lower_limit.value * 0.95, upper_limit.value * 1.05))
                quality_control_measures.append(QualityControlMeasure(
                    concentration=concentration,
                    sigma=sigma(lower_limit, upper_limit, concentration),
                    compliant=True,
                    occurred_at=(datetime.now() - timedelta(days=days_ago)),
                    procedure_id=ProcedureId(),
                    quality_control_level=level + 1,
                    success_lower_limit=upper_limit,
                    success_upper_limit=lower_limit,
                    success_average=average(lower_limit, upper_limit),
                    technique_id=technique_id
                ))
    return quality_control_measures
