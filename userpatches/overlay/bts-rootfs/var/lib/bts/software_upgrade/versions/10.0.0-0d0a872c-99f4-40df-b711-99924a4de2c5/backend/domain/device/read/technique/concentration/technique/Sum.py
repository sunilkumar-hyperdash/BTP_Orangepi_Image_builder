from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Optional, List, Tuple, Union

from common.cqrs.effects import Effect
from common.time.clock.domain.clock import Clock
from common.tools.array import flatten, unique
from domain.device.cuvette_type import CuvetteType
from domain.device.operations.operator_id import OperatorId
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import AbsorbanceCalculator, Issue, \
    AbsorbanceType
from domain.device.read.technique.absorbance.calculators.delta_absorbance_calculator import DeltaAbsorbanceCalculator
from domain.device.read.technique.absorbance.calculators.differential_absorbance_calculator import \
    DifferentialAbsorbanceCalculator
from domain.device.read.technique.absorbance.calculators.fixed_time_absorbance_calculator import \
    FixedTimeAbsorbanceCalculator
from domain.device.read.technique.absorbance.calculators.single_point_absorbance_calculator import \
    SinglePointAbsorbanceCalculator
from domain.device.read.technique.absorbance.entities.absorbance_reading import AbsorbanceReading
from domain.device.read.technique.concentration.baseline.baseline import Baseline
from domain.device.read.technique.concentration.calculators.factor_concentration_calculator import \
    FactorConcentrationCalculator
from domain.device.read.technique.concentration.calculators.standards_concentration_calculator import \
    StandardsConcentrationCalculator
from domain.device.read.technique.concentration.calibration.calibration_point_measure_replica import \
    CalibrationPointMeasureReplica
from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.kinetic.partial_measure_available import \
    PartialMeasureAvailable
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import MeasureTypes, \
    CalibrationTypes, PartialMeasure, ReactionTypes, EnabledDisabledTypes
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.math.functions import mean, slope_intercept
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.dark_reading import DarkReading
from domain.reading.light_reading import LightReading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class Sum:
    reading_type: ReadingType = field(default=None)
    readings: List[PartialMeasure] = field(default_factory=lambda: [])
    clock: Clock = field(default=None)
    definition: TechniqueDefinition = field(default=None)
    baseline: Baseline = field(default=None)
    dark: DarkReading = field(default=None)
    parameters: TechniqueParameters = field(default=None)
    procedure_id: ProcedureId = field(default=None)
    reading_id: ReadingId = field(default=None)
    operator_id: Optional[OperatorId] = field(default=None)

    def __post_init__(self):
        if self.clock is None:
            raise RuntimeError('Cannot create sum without a Clock')
        if self.definition is None:
            raise RuntimeError('Cannot create sum without technique definition')
        if self.baseline is None:
            raise RuntimeError('Cannot create sum without baseline')
        if self.dark is None:
            raise RuntimeError('Cannot create sum without dark')
        if self.parameters is None:
            raise RuntimeError('Cannot create sum without parameters')
        if self.procedure_id is None:
            raise RuntimeError('Cannot create sum without record_id')
        if self.reading_id is None:
            raise RuntimeError('Cannot create sum without reading_id')

    absorbance_calculator: AbsorbanceCalculator = field(default=None)

    def decide_absorbance_calculator(self) -> AbsorbanceCalculator:
        absorbance_calculator = None
        if self.definition.measure_type == MeasureTypes.END_POINT:
            absorbance_calculator = SinglePointAbsorbanceCalculator()
        elif self.definition.measure_type == MeasureTypes.KINETIC:
            absorbance_calculator = DeltaAbsorbanceCalculator(
                seconds_reading=self.definition.reading_time,
                reaction_type=self.definition.reaction_type,
                initial_absorbance_limit=self.definition.initial_absorbance)
        elif self.definition.measure_type == MeasureTypes.DIFFERENTIAL:
            volume_correction_factor = self._get_volume_correction_factor_from_technique_definition()
            absorbance_calculator = DifferentialAbsorbanceCalculator(
                reaction_type=self.definition.reaction_type,
                volume_correction_factor=volume_correction_factor)
        elif self.definition.measure_type == MeasureTypes.FIXED_TIME:
            absorbance_calculator = FixedTimeAbsorbanceCalculator(
                initial_absorbance_limit=self.definition.initial_absorbance,
                seconds_reading=self.definition.reading_time, reaction_type=self.definition.reaction_type)
        else:
            raise RuntimeError(f'Unknown measure type: {self.definition.measure_type}')

        return absorbance_calculator

    def _get_volume_correction_factor_from_technique_definition(self) -> Factor:
        if self.definition.cuvette_type == CuvetteType.DISPOSABLE:
            return self.definition.volume_correction_factor
        return Factor(1.0)

    def concentration_calculator(self):
        if self.definition.calibration == CalibrationTypes.FACTOR:
            return FactorConcentrationCalculator(self.definition.factor)
        elif self.definition.calibration == CalibrationTypes.STANDARD:
            return StandardsConcentrationCalculator(self.parameters.standard_calibration)
        else:
            raise RuntimeError(f'Unknown calibration type: {self.definition.calibration}')

    def apply_adjustment_settings(self, concentration: Concentration) -> Concentration:
        if self.definition.adjustment_factor is None:
            factor = 1
        else:
            factor = self.definition.adjustment_factor.value

        return Concentration(factor * concentration.value + (self.definition.adjustment_constant or 0))

    def apply_dilution_settings(self, concentration: Concentration) -> Concentration:
        if self.definition.dilution_factor is None:
            factor = 1
        else:
            factor = self.definition.dilution_factor.value
        return Concentration(factor * concentration.value)

    def absorbance_replicas_average(self, replicas) -> Absorbance:
        return Absorbance(mean([replica.absorbance.value for replica in replicas]))

    def concentration_from_absorbance(self, absorbance: Absorbance):
        return self.concentration_calculator().from_absorbance(absorbance)

    def add_reading(self, reading: LightReading) -> Tuple[Sum, List[Effect]]:
        calculator = self.absorbance_calculator.add_sample(reading)
        issues = self.absorbance_calculator.find_issues()
        partial_absorbance = calculator.partial_result()
        reading_number = len(self.readings)
        reading_occurred_at = self.__calculate_reading_occurred_at(reading)
        reading_time = self.__calculate_reading_time(reading_occurred_at)
        partial_slope, partial_intercept = self.__calculate_partial_slope_and_intercept(partial_absorbance,
                                                                                        reading_time)
        period_absorbance_per_minute = self.__calculate_period_absorbance(partial_slope)

        new_partial_measure_readings = self.readings + [PartialMeasure(sequence=reading_number,
                                                                       occurred_at=reading_occurred_at.isoformat(),
                                                                       time=reading_time,
                                                                       absorbance=partial_absorbance,
                                                                       period_absorbance=period_absorbance_per_minute,
                                                                       issues=issues
                                                                       )
                                                        ]
        return replace(self, absorbance_calculator=calculator,
                       readings=new_partial_measure_readings), []

    def add_sample_dark(self, dark: DarkReading) -> Sum:
        calculator = self.absorbance_calculator.add_sample_dark(dark=dark)
        return replace(self, absorbance_calculator=calculator)

    def __calculate_reading_time(self, reading_occurred_at: datetime) -> float:
        reading_number = len(self.readings)
        if reading_number == 0:
            return 0
        first_reading_occurred_at = datetime.fromisoformat(self.readings[0].occurred_at)
        time_difference_in_seconds = (reading_occurred_at - first_reading_occurred_at).total_seconds()
        return time_difference_in_seconds

    def __calculate_reading_occurred_at(self, reading: LightReading) -> datetime:
        if self.absorbance_calculator.type == AbsorbanceType.MONOCHROMATIC:
            reading_occurred_at = reading.occurred_at
        else:
            reading_occurred_at = reading.main.occurred_at
        return reading_occurred_at

    def __calculate_partial_slope_and_intercept(self,
                                                partial_absorbance: Absorbance,
                                                reading_time: float) -> (float, float):
        if len(self.readings) == 0:
            return 0.0, 0.0
        partial_readings_values = [[reading.time, reading.absorbance.value] for reading in self.readings] + \
                                  [[reading_time, partial_absorbance.value]]
        slope, intercept = slope_intercept(partial_readings_values)
        if self.definition.reaction_type == ReactionTypes.DECREASING:
            slope = abs(slope)
        return slope, intercept

    def __calculate_period_absorbance(self, period_slope: float):
        if self.definition.measure_type not in {MeasureTypes.KINETIC, MeasureTypes.FIXED_TIME}:
            return None
        return Absorbance(period_slope * 60)

    def calculate_partial(self):
        return self, [PartialMeasureAvailable(current_readings=self.readings,
                                              technique_id=self.definition.id,
                                              reading_id=self.reading_id,
                                              issues=self.readings[-1].issues)]

    def done(self) -> bool:
        return self.absorbance_calculator.is_done()

    def time_until_next_reading(self):
        return self.absorbance_calculator.time_until_next_reading()

    def _calculate_measure_absorbance(self, reading_absorbance: Absorbance) -> Absorbance:
        if self.definition.blank == EnabledDisabledTypes.ENABLED:
            if self.definition.measure_type == MeasureTypes.END_POINT:
                measure_absorbance = self.__calculate_end_point_reading_absorbance(reading_absorbance)
            else:
                measure_absorbance = (reading_absorbance - self.parameters.reagent_blank_absorbance)
        else:
            measure_absorbance = reading_absorbance
        return measure_absorbance

    def _blank(self) -> Optional[Absorbance]:
        if self.definition.blank == EnabledDisabledTypes.ENABLED:
            return self.parameters.reagent_blank_absorbance
        else:
            return None

    def __calculate_end_point_reading_absorbance(self, reading_absorbance):
        if self.definition.reaction_type == ReactionTypes.INCREASING:
            measure_absorbance = (reading_absorbance - self.parameters.reagent_blank_absorbance)
        else:
            measure_absorbance = (self.parameters.reagent_blank_absorbance - reading_absorbance)
        return measure_absorbance

    @staticmethod
    def _reduce_replica_issues(replicas: Union[List[AbsorbanceReading], List[CalibrationPointMeasureReplica]]) \
            -> List[Issue]:
        result = unique(flatten(map(lambda replica: replica.issues, replicas)))
        result.sort(key=lambda x: x.name)
        return result

    def _decide_validity(self, issues: List[Issue]) -> bool:
        issues_that_invalidate = {Issue.OUTSIDE_MEASURABILITY_RANGE, Issue.OUTSIDE_INITIAL_ABSORBANCE_LIMIT,
                                  Issue.SUBSTRATE_DEPLETED, Issue.OUTSIDE_FINAL_BLANK_REACTION_ABSORBANCE_LIMIT}
        return len(issues_that_invalidate.intersection(issues)) == 0
