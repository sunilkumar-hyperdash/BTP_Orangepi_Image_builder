import abc
from datetime import datetime
from typing import List

from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure


class QualityControlMeasureRepository(abc.ABC):
    @abc.abstractmethod
    def search_by_technique_id_and_period(self, technique_id: TechniqueId,
                                          from_date: datetime, to_date: datetime) -> List[QualityControlMeasure]:
        pass

    @abc.abstractmethod
    def by_technique_id_and_period(self, technique_id: TechniqueId,
                                   from_date: datetime, to_date: datetime) -> List[QualityControlMeasure]:
        pass

    @abc.abstractmethod
    def search_last_n_by_technique_id(self, technique_id: TechniqueId,
                                      limit: int) -> List[QualityControlMeasure]:
        pass

    @abc.abstractmethod
    def save(self, measure: QualityControlMeasure) -> None:
        pass

    @abc.abstractmethod
    def delete(self, procedure_id: ProcedureId, level: int) -> None:
        pass
