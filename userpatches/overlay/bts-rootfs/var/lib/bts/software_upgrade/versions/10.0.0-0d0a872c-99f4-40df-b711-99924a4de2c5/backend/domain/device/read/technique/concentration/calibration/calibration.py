from __future__ import annotations

from dataclasses import replace, field, dataclass
from typing import List, Tuple

from common.cqrs.effects import Effect
from domain.device.read.technique.concentration.calculators.standards_concentration_calculator import \
    StandardsConcentrationCalculator
from domain.device.read.technique.concentration.calibration.calibration_error import CalibrationError
from domain.device.read.technique.concentration.calibration.calibration_point_measure_replica import \
    CalibrationPointMeasureReplica
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.Sum import Sum
from domain.device.read.technique.concentration.technique.technique_definition.types import CalibrationPoint, \
    CalibrationPointMeasure
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_updater import \
    set_calibration_point_measure
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.math.functions import mean
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.reading import Reading
from domain.reading.reading_id import ReadingId


@dataclass(frozen=True)
class ReadingData:
    reading_id: ReadingId
    reading_type: ReadingType
    reading: Reading


@dataclass(frozen=True)
class Calibration(Sum):
    calibration_point: int = field(default=None)
    replicas: List[CalibrationPointMeasureReplica] = field(default_factory=lambda: [])
    standard_calibration: List[CalibrationPointMeasure] = field(default=None)

    def __post_init__(self):
        if self.absorbance_calculator is None:
            object.__setattr__(self, 'absorbance_calculator', self.__new_calculator())
        if self.reading_type is None:
            object.__setattr__(self, 'reading_type', ReadingType.CALIBRATION)
        if self.calibration_point is None:
            raise RuntimeError('calibration_point cannot be None')
        if self.standard_calibration is None:
            object.__setattr__(self, 'standard_calibration', self.parameters.standard_calibration)

    def add_replica(self, reading_id: ReadingId, calibration_point: int) -> Calibration:
        return replace(self,
                       absorbance_calculator=self.__new_calculator(),
                       calibration_point=calibration_point,
                       reading_id=reading_id,
                       reading_type=ReadingType.CALIBRATION_REPLICA,
                       readings=[])

    def remove_replica(self, reading_id: ReadingId) -> Tuple[Calibration, List[Effect]]:
        replica_to_remove = list(filter(lambda x: x.id == reading_id, self.replicas))[0]
        new_replicas = list(filter(lambda x: x.id != reading_id, self.replicas))
        calibration_measure = self.__measure_calibration(replica_to_remove.number, replica_to_remove.concentration,
                                                         new_replicas)
        return replace(self, replicas=new_replicas,
                       standard_calibration=calibration_measure[0].standard_calibration_set), calibration_measure

    def calculate(self):
        reading_absorbance = self.absorbance_calculator.calculate()
        measure_absorbance = self._calculate_measure_absorbance(reading_absorbance)
        concentration = self.__get_calibration_point_concentration(self.calibration_point,
                                                                   self.definition.standard_calibration_points)
        issues = self.absorbance_calculator.find_issues()
        new_replicas = self.replicas + [CalibrationPointMeasureReplica(id=self.reading_id,
                                                                       absorbance=measure_absorbance,
                                                                       concentration=concentration,
                                                                       number=self.calibration_point,
                                                                       readings=self.readings,
                                                                       issues=issues)]

        calibration_measure = self.__measure_calibration(self.calibration_point, concentration, new_replicas)
        return replace(self, replicas=new_replicas,
                       standard_calibration=calibration_measure[0].standard_calibration_set), calibration_measure

    def __new_calculator(self):
        return self.decide_absorbance_calculator().add_dark(self.dark).add_baseline(self.baseline.reading)

    def absorbance_replicas_average(self, replicas):
        return Concentration(mean([replica.result.value for replica in replicas]))

    def __get_calibration_point_concentration(self, calibration_point_number: int,
                                              calibration_definition: List[CalibrationPoint]) -> Concentration:
        return next(
            filter(lambda point: point.number == calibration_point_number, calibration_definition)).concentration

    def __calculate_calibration_absorbance_average(self, calibration_point_number: int,
                                                   replica_list: List[CalibrationPointMeasureReplica]) -> Absorbance:
        return Absorbance(mean(
            [replica.absorbance.value
             for replica in filter(lambda point: point.number == calibration_point_number, replica_list)]))

    def __measure_calibration(self, calibration_point: int, concentration: Concentration,
                              replicas: List[CalibrationPointMeasureReplica]) -> List[ConcentrationCalibrationMeasured]:
        procedure_absorbance = self.__calculate_calibration_absorbance_average(calibration_point, replicas)
        new_calibration = set_calibration_point_measure(CalibrationPointMeasure(number=calibration_point,
                                                                                absorbance=procedure_absorbance,
                                                                                concentration=concentration),
                                                        self.standard_calibration)
        factors = StandardsConcentrationCalculator(calibration_points=new_calibration).factors()

        issues = self._reduce_replica_issues(replicas)
        calibration_errors = []
        has_factor_range = self.definition.factor_range is not None
        if has_factor_range and not self.definition.factor_range.covers(factors):
            calibration_errors.append(CalibrationError.FACTOR_OUTSIDE_RANGE)
        return [ConcentrationCalibrationMeasured(
            absorbance=procedure_absorbance,
            calibration_errors=calibration_errors,
            procedure_id=self.procedure_id,
            replicas=replicas,
            sample_units=self.definition.sample_units,
            technique_id=self.definition.id,
            calibration_point=calibration_point,
            concentration=concentration,
            occurred_at=self.clock.now(),
            valid=self._decide_validity(issues),
            operator_id=self.operator_id,
            baseline_reading=self.baseline.reading,
            dark_reading=self.dark,
            standard_factors=factors,
            standard_calibration_set=new_calibration,
            issues=issues,
            completed=len(new_calibration) == len(self.definition.enabled_standard_calibration_points())
        )]
