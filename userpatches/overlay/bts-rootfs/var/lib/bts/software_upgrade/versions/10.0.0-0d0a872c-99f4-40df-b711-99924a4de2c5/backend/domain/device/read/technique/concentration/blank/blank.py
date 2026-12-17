from __future__ import annotations

from dataclasses import replace, dataclass, field
from typing import List, Tuple

from common.cqrs.effects import Effect
from common.tools.array import unique
from domain.device.read.technique.absorbance.entities.absorbance_reading import AbsorbanceReading
from domain.device.read.technique.absorbance.calculators.absorbance_calculator import Issue
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.technique.Sum import Sum
from domain.device.read.technique.concentration.technique.kinetic.partial_measure_available import \
    PartialMeasureAvailable
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import ReactionTypes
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
class Blank(Sum):
    replicas: List[AbsorbanceReading] = field(default_factory=lambda: [])

    def __post_init__(self):
        if self.absorbance_calculator is None:
            object.__setattr__(self, 'absorbance_calculator', self.__new_calculator())
        if self.reading_type is None:
            object.__setattr__(self, 'reading_type', ReadingType.BLANK)

    def add_replica(self, reading_id: ReadingId):
        return replace(self,
                       absorbance_calculator=self.__new_calculator(),
                       reading_id=reading_id,
                       reading_type=ReadingType.BLANK_REPLICA,
                       readings=[])

    def remove_replica(self, reading_id: ReadingId) -> Tuple[Blank, List[Effect]]:
        new_replicas = list(filter(lambda x: x.id != reading_id, self.replicas))
        return replace(self, replicas=new_replicas), self.__measure_blank(new_replicas)

    def calculate(self):
        final_reaction_absorbance = self.absorbance_calculator.final_reaction_absorbance()
        issues = unique(self.__find_blank_issues(final_reaction_absorbance, self.definition))
        issues.sort(key=lambda x: x.name)
        new_replicas = self.replicas + \
                       [AbsorbanceReading(id=self.reading_id,
                                          readingType=self.reading_type,
                                          result=self.absorbance_calculator.calculate(),
                                          valid=self._decide_validity(issues),
                                          readings=self.readings,
                                          reaction_final_absorbance=final_reaction_absorbance,
                                          issues=issues
                                          )]
        return replace(self, replicas=new_replicas), self.__measure_blank(new_replicas)

    def calculate_partial(self):
        return self, [PartialMeasureAvailable(current_readings=[replace(x, issues=[]) for x in self.readings],
                                              technique_id=self.definition.id,
                                              reading_id=self.reading_id)]

    def __new_calculator(self):
        return self.decide_absorbance_calculator().add_dark(self.dark).add_baseline(self.baseline.reading)

    def __calculate_absorbance_average(self, replica_list: List[AbsorbanceReading]) -> Absorbance:
        return Absorbance(mean([replica.result.value for replica in replica_list]))

    def __calculate_final_reaction_absorbance_average(self, replica_list: List[AbsorbanceReading]) -> Absorbance:
        return Absorbance(mean([replica.reaction_final_absorbance.value for replica in replica_list]))

    def __measure_blank(self, replicas: List[abs]):
        procedure_absorbance = self.__calculate_absorbance_average(replicas)
        issues = self._reduce_replica_issues(replicas)

        return [ConcentrationBlankMeasured(absorbance=procedure_absorbance,
                                           procedure_id=self.procedure_id,
                                           replicas=replicas,
                                           technique_id=self.definition.id,
                                           valid=self._decide_validity(issues),
                                           occurred_at=self.clock.now(),
                                           operator_id=self.operator_id,
                                           baseline_reading=self.baseline.reading,
                                           dark_reading=self.dark,
                                           issues=issues,
                                           )]

    def __find_blank_issues(self, final_blank_absorbance: Absorbance, definition: TechniqueDefinition):
        issues = []
        if self.definition.blank_upper_limit is None:
            return []
        if self.definition.reaction_type == ReactionTypes.INCREASING:
            issues += [
                Issue.OUTSIDE_FINAL_BLANK_REACTION_ABSORBANCE_LIMIT] if final_blank_absorbance >= definition.blank_upper_limit else []
        else:
            issues += [
                Issue.OUTSIDE_FINAL_BLANK_REACTION_ABSORBANCE_LIMIT] if final_blank_absorbance <= definition.blank_upper_limit else []
        issues.sort(key=lambda x: x.name)
        return issues
