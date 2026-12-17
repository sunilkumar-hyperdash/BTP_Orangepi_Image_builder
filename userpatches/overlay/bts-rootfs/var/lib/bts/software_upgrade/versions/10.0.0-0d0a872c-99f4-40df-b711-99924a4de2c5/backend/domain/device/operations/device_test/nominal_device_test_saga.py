import random
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import List, Tuple

from polypie import polymorphic

from common.cqrs.effects import Effect
from domain.device.operations.device_test.cancel_nominal_device_test import CancelNominalDeviceTest
from domain.device.operations.device_test.start_nominal_device_test import StartNominalDeviceTest
from domain.device.read.device.new_light_reading_available import NewLightReadingAvailable
from domain.device.read.device.perform_reading_command import PerformMonochromaticReading
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.temperature.events.temperature_reached import TemperatureReached
from domain.measure.absorbance.absorbance import Absorbance
from domain.printing.print_absorbance_measure import PrintAbsorbanceMeasure
from domain.printing.printing_end import PrintingDoneEvent
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId


class NominalDeviceTestSagaStages(Enum):
    FREE = 'FREE'
    PUMPING = 'PUMPING'
    TEMPERATURE_UP = 'TEMPERATURE_UP'
    READING = 'READING'
    PRINTING = 'PRINTING'
    TEMPERATURE_DOWN = 'TEMPERATURE_DOWN'


@dataclass(frozen=True)
class NominalDeviceTestSagaState:
    stage: NominalDeviceTestSagaStages = field(default=NominalDeviceTestSagaStages.FREE)


class NominalDeviceTestSaga:
    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: StartNominalDeviceTest) \
            -> Tuple[NominalDeviceTestSagaState, List[Effect]]:
        return self.start_process(state)

    def start_process(self, state):
        return replace(state, stage=NominalDeviceTestSagaStages.PUMPING), [Sip(200, 20)]

    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: PumpingDone) -> Tuple[
        NominalDeviceTestSagaState, List[Effect]]:
        if state.stage == NominalDeviceTestSagaStages.PUMPING:
            return replace(state, stage=NominalDeviceTestSagaStages.TEMPERATURE_UP), [
                SetSampleTemperature(Temperature(37))]
        else:
            return state, []

    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: TemperatureReached) -> Tuple[
        NominalDeviceTestSagaState, List[Effect]]:
        if state.stage == NominalDeviceTestSagaStages.TEMPERATURE_UP:
            return replace(state, stage=NominalDeviceTestSagaStages.READING), \
                   [PerformMonochromaticReading(
                       parameters=LedReadingParameters(led_number=random.randint(0, 7),
                                                       intensity=100,
                                                       integration_time=10),
                       type=ReadingType.BASELINE,
                       reading_id=ReadingId()
                   )]
        elif state.stage == NominalDeviceTestSagaStages.TEMPERATURE_DOWN:
            return self.start_process(state)
        else:
            return state, []

    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: NewLightReadingAvailable) \
            -> Tuple[NominalDeviceTestSagaState, List[Effect]]:
        if state.stage == NominalDeviceTestSagaStages.READING:
            return replace(state, stage=NominalDeviceTestSagaStages.PRINTING), \
                   [PrintAbsorbanceMeasure(
                       parameters=AbsorbanceReadingParameters(
                           main_wavelength=505,
                           reading_mode=ReadingMode.MONOCHROMATIC,
                           sample_volume=400,
                           stabilization_time=10,
                           temperature=Temperature(37),
                           type=ReadingType.ABSORBANCE_BASELINE,
                           reference_wavelength=None
                       ),
                       result=Absorbance(2)
                   )]
        else:
            return state, []

    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: PrintingDoneEvent) -> Tuple[
        NominalDeviceTestSagaState, List[Effect]]:
        if state.stage == NominalDeviceTestSagaStages.PRINTING:
            return replace(state, stage=NominalDeviceTestSagaStages.TEMPERATURE_DOWN), [
                SetSampleTemperature(Temperature(25))]
        else:
            return state, []

    @polymorphic
    def handle(self, state: NominalDeviceTestSagaState, _: CancelNominalDeviceTest) \
            -> Tuple[NominalDeviceTestSagaState, List[Effect]]:
        return replace(state, stage=NominalDeviceTestSagaStages.FREE), []
