from typing import List, Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository
from domain.measure.concentration.quality_control.queries import GetLastNQualityControlMeasuresQuery


class QueryLastNQualityControlMeasuresByTechniqueId:
    @inject
    def __init__(self, repository: QualityControlMeasureRepository):
        self.repository = repository

    def execute(self, query: GetLastNQualityControlMeasuresQuery) -> Dict[str, List[QualityControlMeasure]]:
        result = {'quality_control_measures': [ascustomdict(obj) for obj in
                                               self.repository.search_last_n_by_technique_id(query.technique_id,
                                                                                             limit=query.limit)]}
        return result
