from injector import inject
from polypie import polymorphic

from apps.api.app.tools import FromUntypedDict
from common.cqrs.event_bus.domain.projection import Projection
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.historical_record_deleted import HistoricalRecordDeleted
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure, \
    quality_control_measure_in
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured


class QualityControlMeasureProjection(Projection):
    @inject
    def __init__(self, quality_control_measure_repository: QualityControlMeasureRepository,
                 from_untyped_dict: FromUntypedDict):
        self.quality_control_measure_repository = quality_control_measure_repository
        self.from_untyped_dict = from_untyped_dict

    @polymorphic
    def handle(self, event: QualityControlMeasured) -> QualityControlMeasure:
        return quality_control_measure_in(event)

    @polymorphic
    def handle(self, event: HistoricalRecordDeleted):
        if event.historical_record['reading_type'] == ReadingType.QUALITY_CONTROL.value:
            record = self.from_untyped_dict(QualityControlMeasured,
                                            event.historical_record['measure'])
            self.quality_control_measure_repository.delete(record.procedure_id,
                                                           record.quality_control_level)
        return None
