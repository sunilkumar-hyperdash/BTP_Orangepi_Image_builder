from typing import List, Tuple

from injector import inject
from polypie import polymorphic

from common.cqrs.effects import Event
from common.cqrs.event_bus.domain.projection import Projection
from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord
from domain.measure.concentration.historical_data.historical_record_updated import HistoricalRecordListUpdated
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured


class HistoricalDataProjection(Projection):
    @inject
    def __init__(self,
                 technique_definition_repository: TechniqueDefinitionsRepository,
                 technique_parameters_repository: TechniqueParametersRepository):
        self.technique_definition_repository = technique_definition_repository
        self.technique_parameters_repository = technique_parameters_repository

    @polymorphic
    def handle(self, event: QualityControlMeasured) -> Tuple[HistoricalRecord, List[Event]]:
        technique = self.technique_definition_repository.by_id(event.technique_id)
        parameters = self.technique_parameters_repository.search_by_id(event.technique_id)
        return HistoricalRecord(
            id=f'{event.procedure_id.serialize()}-{event.quality_control_level}',
            reading_type=ReadingType.QUALITY_CONTROL,
            technique_id=event.technique_id,
            technique_name=technique.name,
            occurred_at=event.occurred_at,
            measure=event,
            technique_parameters=parameters
        ), [HistoricalRecordListUpdated()]

    @polymorphic
    def handle(self, event: ConcentrationSampleMeasured) -> Tuple[HistoricalRecord, List[Event]]:
        technique = self.technique_definition_repository.by_id(event.technique_id)
        parameters = self.technique_parameters_repository.search_by_id(event.technique_id)
        return HistoricalRecord(
            id=event.procedure_id.serialize(),
            reading_type=ReadingType.SAMPLE,
            technique_id=event.technique_id,
            technique_name=technique.name,
            occurred_at=event.occurred_at,
            sample_id=event.sample_id,
            measure=event,
            technique_parameters=parameters
        ), [HistoricalRecordListUpdated()]

    @polymorphic
    def handle(self, event: ConcentrationCalibrationMeasured) -> Tuple[HistoricalRecord, List[Event]]:
        technique = self.technique_definition_repository.by_id(event.technique_id)
        parameters = self.technique_parameters_repository.search_by_id(event.technique_id)
        return HistoricalRecord(
            id=event.procedure_id.serialize(),
            reading_type=ReadingType.CALIBRATION,
            technique_id=event.technique_id,
            technique_name=technique.name,
            occurred_at=event.occurred_at,
            measure=event,
            technique_parameters=parameters,
        ), [HistoricalRecordListUpdated()]

    @polymorphic
    def handle(self, event: ConcentrationBlankMeasured) -> Tuple[HistoricalRecord, List[Event]]:
        technique = self.technique_definition_repository.by_id(event.technique_id)
        parameters = self.technique_parameters_repository.search_by_id(event.technique_id)
        return HistoricalRecord(
            id=event.procedure_id.serialize(),
            reading_type=ReadingType.BLANK,
            technique_id=event.technique_id,
            technique_name=technique.name,
            occurred_at=event.occurred_at,
            measure=event,
            technique_parameters=parameters
        ), [HistoricalRecordListUpdated()]

    @polymorphic
    def handle(self, event: AbsorbanceMeasured) -> Tuple[HistoricalRecord, List[Event]]:
        absorbance_technique_id = TechniqueId('8af8e566-7a26-4aa4-8a7e-4ac497cc008e')
        return HistoricalRecord(
            id=event.reading_id.serialize(),
            reading_type=ReadingType.ABSORBANCE_SAMPLE,
            technique_id=absorbance_technique_id,
            technique_name='ABSORBANCE',
            occurred_at=event.occurred_at,
            measure=event,
            technique_parameters=None
        ), [HistoricalRecordListUpdated()]
