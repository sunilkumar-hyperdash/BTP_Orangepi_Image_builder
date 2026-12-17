from typing import List, Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.time.period import get_datetime_for_time_period
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository
from domain.measure.concentration.quality_control.queries import GetQualityControlMeasuresQuery


class QueryQualityControlMeasuredByTechniqueId:
    @inject
    def __init__(self, repository: QualityControlMeasureRepository):
        self.repository = repository

    def execute(self, query: GetQualityControlMeasuresQuery) -> Dict[str, List[QualityControlMeasure]]:
        from_date = get_datetime_for_time_period(query.end_date, query.time_period)
        result = {'quality_control_measures': [ascustomdict(obj) for obj in
                                               self.repository.search_by_technique_id_and_period(query.technique_id,
                                                                                                 from_date=from_date,
                                                                                                 to_date=query.end_date)]}
        return result
