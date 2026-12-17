import random
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import List, Tuple

from polypie import polymorphic

from common.cqrs.effects import Effect
from domain.device.operations.device_test.cancel_all_in_device_test import CancelAllInDeviceTest
from domain.device.operations.device_test.start_all_in_device_test import StartAllInDeviceTest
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


class AllInDeviceTestSagaStages(Enum):
    FREE = 'FREE'
    RUNNING = 'RUNNING'


@dataclass(frozen=True)
class AllInDeviceTestSagaState:
    stage: AllInDeviceTestSagaStages = field(default=AllInDeviceTestSagaStages.FREE)


class AllInDeviceTestSaga:
    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, _: StartAllInDeviceTest) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        return self.start_process(state)

    def start_process(self, state):
        return replace(state, stage=AllInDeviceTestSagaStages.RUNNING), [Sip(200, 20),
                                                                         SetSampleTemperature(Temperature(37)),
                                                                         PrintAbsorbanceMeasure(
                                                                             parameters=AbsorbanceReadingParameters(
                                                                                 main_wavelength=505,
                                                                                 reading_mode=ReadingMode.MONOCHROMATIC,
                                                                                 sample_volume=400,
                                                                                 stabilization_time=10,
                                                                                 temperature=Temperature(37),
                                                                                 type=ReadingType.ABSORBANCE_BASELINE,
                                                                                 reference_wavelength=None),
                                                                             result=Absorbance(2))
                                                                         ]

    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, _: PumpingDone) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        if state.stage == AllInDeviceTestSagaStages.RUNNING:
            return state, [Sip(200, 20)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, event: TemperatureReached) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        if state.stage == AllInDeviceTestSagaStages.RUNNING:
            return state, [
                SetSampleTemperature(Temperature(37) if event.temperature == Temperature(25) else Temperature(25))]
        else:
            return state, []

    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, _: NewLightReadingAvailable) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        if state.stage == AllInDeviceTestSagaStages.RUNNING:
            return state, \
                   [PerformMonochromaticReading(
                       parameters=LedReadingParameters(led_number=random.randint(0, 7),
                                                       intensity=100,
                                                       integration_time=10),
                       type=ReadingType.BASELINE,
                       reading_id=ReadingId()
                   )]
        else:
            return state, []

    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, _: PrintingDoneEvent) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        if state.stage == AllInDeviceTestSagaStages.RUNNING:
            return state, [SetSampleTemperature(Temperature(25))]
        else:
            return state, []

    @polymorphic
    def handle(self, state: AllInDeviceTestSagaState, _: CancelAllInDeviceTest) -> \
            Tuple[AllInDeviceTestSagaState, List[Effect]]:
        return replace(state, stage=AllInDeviceTestSagaStages.FREE), []
