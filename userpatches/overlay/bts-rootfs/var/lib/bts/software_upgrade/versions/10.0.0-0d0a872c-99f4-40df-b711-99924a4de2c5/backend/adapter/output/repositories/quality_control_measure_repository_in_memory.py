from datetime import datetime
from typing import List

from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import \
    UnknownQualityControlMeasure
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository


class QualityControlMeasureRepositoryInMemory(QualityControlMeasureRepository):
    def __init__(self):
        self.quality_control_measured_by_process_id_and_level = {}

    def search_by_technique_id_and_period(self,
                                          technique_id: TechniqueId,
                                          from_date: datetime,
                                          to_date: datetime) -> List[QualityControlMeasure]:
        return [measure for measure in self.quality_control_measured_by_process_id_and_level.values()
                if measure.technique_id == technique_id and from_date <= measure.occurred_at <= to_date]

    def by_technique_id_and_period(self, technique_id: TechniqueId,
                                   from_date: datetime, to_date: datetime) -> List[QualityControlMeasure]:
        measures = self.search_by_technique_id_and_period(technique_id, from_date, to_date)
        if not measures:
            raise UnknownQualityControlMeasure(
                'Could not find Quality Control Measure by technique_id {}'.format(technique_id.serialize()))
        return measures

    def search_last_n_by_technique_id(self, technique_id: TechniqueId,
                                      limit: int) -> List[QualityControlMeasure]:
        return self.__search_last_n_by_technique_id_and_quality_level(1, technique_id, limit) \
               + self.__search_last_n_by_technique_id_and_quality_level(2, technique_id, limit) \
               + self.__search_last_n_by_technique_id_and_quality_level(3, technique_id, limit) \
               + self.__search_last_n_by_technique_id_and_quality_level(4, technique_id, limit) \
               + self.__search_last_n_by_technique_id_and_quality_level(5, technique_id, limit)

    def save(self, measure: QualityControlMeasure) -> None:
        self.quality_control_measured_by_process_id_and_level[
            f'{measure.procedure_id.serialize()}{str(measure.quality_control_level)}'] = measure

    def delete(self, procedure_id: ProcedureId, level: int) -> None:
        del self.quality_control_measured_by_process_id_and_level[f"{procedure_id.serialize()}{level}"]

    def __search_last_n_by_technique_id_and_quality_level(self, quality_level, technique_id, limit):
        return sorted([measure for measure in
                       self.quality_control_measured_by_process_id_and_level.values()
                       if measure.technique_id == technique_id and measure.quality_control_level == quality_level],
                      key=lambda it: it.occurred_at)[::-1][:limit]
