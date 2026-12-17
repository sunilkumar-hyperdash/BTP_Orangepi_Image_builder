from __future__ import annotations

from dataclasses import replace, field, dataclass
from typing import List, Tuple, Optional

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from common.tools.array import unique
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.concentration_measure import ConcentrationMeasure
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.sample.measure_concentration_range_issues import \
    concentration_outside_normal_range, concentration_outside_measurability_range, concentration_outside_higher_range
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.Sum import Sum
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import EnabledDisabledTypes, \
    MeasureTypes
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.light_reading import LightReading
from domain.reading.reading_id import ReadingId

logger = get_logger(__name__)


@dataclass(frozen=True)
class Sample(Sum):
    sample_id: Optional[SampleId] = field(default=None)
    replicas: List[ConcentrationMeasure] = field(default_factory=lambda: [])

    def __post_init__(self):
        if self.absorbance_calculator is None:
            object.__setattr__(self, 'absorbance_calculator', self.__new_calculator())
        if self.reading_type is None:
            object.__setattr__(self, 'reading_type', ReadingType.SAMPLE)

    def add_reading(self, reading: LightReading) -> Tuple[Sample, List[Effect]]:
        my_sum, effects = super(Sample, self).add_reading(reading)
        [*readings, last_reading] = my_sum.readings
        if last_reading.period_absorbance is not None:
            period_absorbance = (last_reading.period_absorbance - self.parameters.reagent_blank_absorbance) \
                if self.definition.blank == EnabledDisabledTypes.ENABLED \
                else last_reading.period_absorbance
            readings = [*readings, replace(last_reading,
                                           period_concentration=self.apply_dilution_settings(
                                               self.apply_adjustment_settings(
                                                   self.concentration_from_absorbance(
                                                       period_absorbance))))]
            my_sum = replace(my_sum, readings=readings)

        return my_sum, effects

    def add_replica(self, reading_id: ReadingId):
        return replace(self,
                       absorbance_calculator=self.__new_calculator(),
                       reading_id=reading_id,
                       reading_type=ReadingType.SAMPLE_REPLICA,
                       readings=[])

    def remove_replica(self, reading_id: ReadingId) -> Tuple[Sample, List[Effect]]:
        new_replicas = list(filter(lambda x: x.id != reading_id, self.replicas))
        return replace(self, replicas=new_replicas), self.__measure_procedure_concentration(new_replicas)

    def calculate(self) -> Tuple[Sample, List[Effect]]:
        if self.definition.measure_type == MeasureTypes.KINETIC:
            reading_absorbance = self.__get_kinetic_measure_absorbance()
        else:
            reading_absorbance = self.absorbance_calculator.calculate()
        measure_absorbance = self._calculate_measure_absorbance(reading_absorbance)

        concentration = self.apply_adjustment_settings(
            self.apply_dilution_settings(self.concentration_from_absorbance(measure_absorbance)))

        issues = unique(
            self.absorbance_calculator.find_issues() + self.__find_sample_issues(concentration, self.definition))

        new_replicas = self.replicas + [ConcentrationMeasure(id=self.reading_id,
                                                             result=concentration,
                                                             absorbance=measure_absorbance,
                                                             readingType=self.reading_type,
                                                             valid=self._decide_validity(issues),
                                                             normal=Issue.OUTSIDE_NORMAL_RANGE not in issues,
                                                             readings=self.readings,
                                                             issues=issues
                                                             )]
        return replace(self, replicas=new_replicas), self.__measure_procedure_concentration(new_replicas)

    def __get_kinetic_measure_absorbance(self) -> Absorbance:
        if not self.readings:
            return Absorbance(0)
        else:
            return self.readings[-1].period_absorbance

    def __find_sample_issues(self, concentration: Concentration, definition: TechniqueDefinition) \
            -> List[Issue]:
        issues = []
        if concentration_outside_normal_range(concentration, definition):
            issues += [Issue.OUTSIDE_NORMAL_RANGE]
        if concentration_outside_measurability_range(concentration, definition):
            issues += [Issue.OUTSIDE_MEASURABILITY_RANGE]
        if concentration_outside_higher_range(concentration, definition):
            issues += [Issue.OUTSIDE_HIGHER_RANGE]

        issues.sort(key=lambda x: x.name)
        return issues


    def __measure_procedure_concentration(self, replicas):
        procedure_absorbance = self.absorbance_replicas_average(replicas)
        procedure_concentration = self.apply_dilution_settings(
            self.apply_adjustment_settings(self.concentration_from_absorbance(procedure_absorbance)))

        issues = unique(self._reduce_replica_issues(replicas) + self.__find_sample_issues(procedure_concentration,
                                                                                          self.definition))
        issues.sort(key=lambda x: x.name)
        return [ConcentrationSampleMeasured(concentration=procedure_concentration,
                                            absorbance=procedure_absorbance,
                                            occurred_at=self.clock.now(),
                                            procedure_id=self.procedure_id,
                                            replicas=replicas,
                                            sample_units=self.definition.sample_units,
                                            technique_id=self.parameters.technique_id,
                                            valid=self._decide_validity(issues),
                                            normal=Issue.OUTSIDE_NORMAL_RANGE not in issues,
                                            sample_id=self.sample_id,
                                            operator_id=self.operator_id,
                                            baseline_reading=self.baseline.reading,
                                            dark_reading=self.dark,
                                            issues=issues,
                                            blank=self._blank()
                                            )]

    def __new_calculator(self):
        return self.decide_absorbance_calculator().add_dark(self.dark).add_baseline(self.baseline.reading)
