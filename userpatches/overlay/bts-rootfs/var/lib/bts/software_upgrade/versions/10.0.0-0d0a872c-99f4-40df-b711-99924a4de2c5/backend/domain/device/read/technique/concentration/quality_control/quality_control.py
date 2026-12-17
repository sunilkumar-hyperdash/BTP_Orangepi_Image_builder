from __future__ import annotations

from dataclasses import field, dataclass, replace
from typing import List, Tuple

from common.cqrs.effects import Effect
from domain.device.read.technique.concentration.concentration import sigma, average
from domain.device.read.technique.concentration.technique.Sum import Sum
from domain.device.read.technique.concentration.technique.technique_definition.types import QualityControlPoint, \
    EnabledDisabledTypes
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured
from domain.reading.light_reading import LightReading
from domain.reading.reading import Reading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class ReadingData:
    reading_id: ReadingId
    reading_type: ReadingType
    reading: Reading


@dataclass(frozen=True)
class QualityControl(Sum):
    level: int = field(default=None)

    def __post_init__(self):
        if self.absorbance_calculator is None:
            object.__setattr__(self, 'absorbance_calculator', self.__new_calculator())
        if self.reading_type is None:
            object.__setattr__(self, 'reading_type', ReadingType.QUALITY_CONTROL)

        if self.level is None:
            raise RuntimeError('Cannot perform a Quality Control without a level')

    def add_replica(self, reading_id: ReadingId, level: int):
        raise NotImplementedError('Can not add replicas to quality control')

    def add_reading(self, reading: LightReading) -> Tuple[QualityControl, List[Effect]]:
        my_sum, effects = super(QualityControl, self).add_reading(reading)
        [*readings, last_reading] = my_sum.readings
        if last_reading.period_absorbance is not None:
            period_absorbance = (
                    last_reading.period_absorbance - self.parameters.reagent_blank_absorbance) if self.definition.blank == EnabledDisabledTypes.ENABLED else last_reading.period_absorbance
            readings = [*readings, replace(last_reading,
                                           period_concentration=self.apply_dilution_settings(
                                               self.apply_adjustment_settings(
                                                   self.concentration_from_absorbance(period_absorbance))))]
            my_sum = replace(my_sum, readings=readings)

        return my_sum, effects

    def calculate(self):
        reading_absorbance = self.absorbance_calculator.calculate()
        measure_absorbance = self._calculate_measure_absorbance(reading_absorbance)
        concentration = self.apply_dilution_settings(self.concentration_from_absorbance(measure_absorbance))
        current_control_data = self.__get_quality_control_number_data(self.level,
                                                                      self.definition.quality_control_definition)
        return self, [QualityControlMeasured(
            concentration=concentration,
            sigma=sigma(current_control_data.success_lower_limit,
                        current_control_data.success_upper_limit,
                        concentration),
            absorbance=measure_absorbance,
            procedure_id=self.procedure_id,
            technique_id=self.definition.id,
            compliant=current_control_data.success_lower_limit.value <= concentration.value <= current_control_data.success_upper_limit.value,
            occurred_at=self.clock.now(),
            quality_control_level=self.level,
            quality_control_lot=current_control_data.lot,
            success_upper_limit=current_control_data.success_upper_limit,
            success_lower_limit=current_control_data.success_lower_limit,
            success_average=average(current_control_data.success_lower_limit,
                                    current_control_data.success_upper_limit),
            readings=self.readings,
            sample_units=self.definition.sample_units,
            operator_id=self.operator_id,
            baseline_reading=self.baseline.reading,
            issues=self.absorbance_calculator.find_issues(),
            dark_reading=self.dark)]

    def __get_quality_control_number_data(self, quality_control_level: int,
                                          quality_control_definition: List[QualityControlPoint]) -> QualityControlPoint:
        return next(filter(lambda point: point.quality_control_level == quality_control_level,
                           quality_control_definition))

    def __new_calculator(self):
        return self.decide_absorbance_calculator().add_dark(self.dark).add_baseline(self.baseline.reading)
