from dataclasses import dataclass, field, replace
from enum import Enum
from typing import List, Tuple

from injector import inject
from polypie import polymorphic

from common.cqrs.effects import Effect
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.time.clock.domain.clock import Clock
from domain.device.cuvette_type import CuvetteType
from domain.device.operations.sat_procedures.wavelength_calibration_values.calibrate_all_wavelengths_cancelled import \
    CalibrateAllWavelengthsCancelled
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.technique.absorbance.events.absorbance_measure_cancelled import AbsorbanceMeasureCancelled
from domain.device.read.technique.concentration.technique.concentration_measure_cancelled import \
    ConcentrationMeasureCancelled
from domain.device.read.technique.sum_placing.incubation_time_expired import IncubationTimeExpired
from domain.device.read.technique.sum_placing.place_sum import PlaceSum
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.read.technique.sum_placing.spit import Spit
from domain.device.read.technique.sum_placing.stabilization_time_expired import StabilizationTimeExpired
from domain.device.read.technique.sum_placing.start_incubating import StartIncubating
from domain.device.read.technique.sum_placing.start_stabilizing import StartStabilizing
from domain.device.read.technique.sum_placing.sum_placed import SUMPlaced
from domain.device.read.technique.sum_placing.sum_ready_to_measure import SUMReadyToMeasure
from domain.device.read.technique.sum_placing.sum_removed import SUMRemoved
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.device.read.technique.sum_placing.waiting_for_sum import WaitingForSum
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.temperature.events.temperature_stabilized import TemperatureStabilized
from domain.reading.reading_id import ReadingId


class PlaceSumSagaStages(Enum):
    FREE = 'FREE'
    INCUBATING = 'INCUBATING'
    PLACING_SAMPLE = 'PLACING_SAMPLE'
    PLACING_SAMPLE_STEP_CORRECTION = 'PLACING_SAMPLE_STEP_CORRECTION'
    SIPPING_SAMPLE = 'SIPPING'
    STABILIZING = 'STABILIZING'
    WAITING_FOR_READING = 'WAITING_FOR_READING'
    WAITING_FOR_SUM = 'WAITING_FOR_SUM'
    WAITING_TO_REACH_TEMPERATURE = 'WAITING_TO_REACH_TEMPERATURE'
    WAITING_TO_REMOVE_SUM = 'WAITING_TO_REMOVE_SUM'


@dataclass(frozen=True)
class PlaceSumSagaState:
    stage: PlaceSumSagaStages = field(default=PlaceSumSagaStages.FREE)
    incubation_time: int = field(default=0)
    reading_id: ReadingId = field(default=None)
    stabilization_time: int = field(default=0)
    sample_volume: int = field(default=0)
    temperature: Temperature = field(default=Temperature(37))
    cuvette_type: CuvetteType = field(default=CuvetteType.FLOW_CELL)
    carryover_movement: bool = field(default=False)
    forward_steps_correction: int = field(default=0)
    backward_steps_correction: int = field(default=0)


class BtsPlaceSumSaga:
    @inject
    def __init__(self, device_parameters: DeviceParametersProvider, clock: Clock):
        self.clock = clock
        self.device_parameters_provider = device_parameters

    @polymorphic
    def handle(self, state: PlaceSumSagaState, command: PlaceSum) -> Tuple[PlaceSumSagaState, List[Effect]]:
        return (replace(state,
                       reading_id=command.reading_id,
                       stage=PlaceSumSagaStages.WAITING_TO_REACH_TEMPERATURE,
                       incubation_time=command.incubation_time,
                       stabilization_time=command.stabilization_time,
                       sample_volume=command.sample_volume,
                       temperature=command.temperature,
                       cuvette_type=command.cuvette_type,
                       carryover_movement=command.carryover_movement,
                       forward_steps_correction=command.forward_steps_correction,
                       backward_steps_correction=command.backward_steps_correction),
                [SetSampleTemperature(temperature=command.temperature)])

    @polymorphic
    def handle(self, state: PlaceSumSagaState, effect: TemperatureStabilized) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage == PlaceSumSagaStages.WAITING_TO_REACH_TEMPERATURE and \
                state.temperature == effect.user_desired_temperature:
            return replace(state, stage=PlaceSumSagaStages.WAITING_FOR_SUM), [WaitingForSum()]
        elif state.stage == PlaceSumSagaStages.WAITING_TO_REACH_TEMPERATURE and \
                state.temperature != effect.user_desired_temperature:
            return state, [SetSampleTemperature(temperature=state.temperature)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: SUMPlaced) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage != PlaceSumSagaStages.WAITING_FOR_SUM:
            return state, []
        if state.cuvette_type == CuvetteType.DISPOSABLE:
            return self.__handle_placing_sum(state)

        device_parameters = self.device_parameters_provider.provide()
        steps_to_sip = device_parameters.steps_by_10_ul * state.sample_volume / 10
        speed = device_parameters.sipping_speed
        return replace(state, stage=PlaceSumSagaStages.SIPPING_SAMPLE), [Sip(steps=int(steps_to_sip), speed=speed)]

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: SUMRemoved) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage != PlaceSumSagaStages.WAITING_TO_REMOVE_SUM:
            return state, []
        device_parameters = self.device_parameters_provider.provide()
        speed = device_parameters.sipping_speed
        steps_to_position = device_parameters.steps_until_cuvette
        if state.carryover_movement:
            steps_to_position = steps_to_position + state.forward_steps_correction
        return replace(state, stage=PlaceSumSagaStages.PLACING_SAMPLE), \
               [Sip(steps=steps_to_position, speed=speed)]

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: PumpingDone) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage == PlaceSumSagaStages.SIPPING_SAMPLE:
            return replace(state, stage=PlaceSumSagaStages.WAITING_TO_REMOVE_SUM), []
        if state.stage == PlaceSumSagaStages.PLACING_SAMPLE:
            if state.carryover_movement:
                return self.__apply_backward_steps_correction_to_placing_sum(state)
            return self.__finish_placing_sum(state)
        if state.stage == PlaceSumSagaStages.PLACING_SAMPLE_STEP_CORRECTION:
            return self.__finish_placing_sum(state)
        return state, []

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: IncubationTimeExpired) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage == PlaceSumSagaStages.INCUBATING:
            return self.__sum_placed(state)
        else:
            return state, []

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: StabilizationTimeExpired) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.stage == PlaceSumSagaStages.STABILIZING:
            return self.__sum_placed(state)
        else:
            return state, []

    # FIXME Too much knowledge about other sagas here, these should be a command sent from absorbance or concentration
    # FIXME saga
    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: ConcentrationMeasureCancelled) -> Tuple[
        PlaceSumSagaState, List[Effect]]:
        if state.stage != PlaceSumSagaStages.FREE:
            return PlaceSumSagaState(), [CancelScheduledEvents(key=state.reading_id.serialize())]
        else:
            return state, []

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: AbsorbanceMeasureCancelled) -> Tuple[
        PlaceSumSagaState, List[Effect]]:
        if state.stage != PlaceSumSagaStages.FREE:
            return PlaceSumSagaState(), [CancelScheduledEvents(key=state.reading_id.serialize())]
        else:
            return state, []

    @polymorphic
    def handle(self, state: PlaceSumSagaState, _: CalibrateAllWavelengthsCancelled) -> Tuple[
        PlaceSumSagaState, List[Effect]]:
        if state.stage != PlaceSumSagaStages.FREE:
            return PlaceSumSagaState(), [CancelScheduledEvents(key=state.reading_id.serialize())]
        else:
            return state, []

    def __handle_placing_sum(self, state: PlaceSumSagaState) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.incubation_time != 0:
            return self.__incubate(state)
        elif state.stabilization_time != 0:
            return self.__stabilize(state)
        else:
            return self.__sum_placed(state)

    def __apply_backward_steps_correction_to_placing_sum(self, state: PlaceSumSagaState) -> \
            Tuple[PlaceSumSagaState, List[Effect]]:
        device_parameters = self.device_parameters_provider.provide()
        speed = device_parameters.sipping_speed
        return (replace(state, stage=PlaceSumSagaStages.PLACING_SAMPLE_STEP_CORRECTION),
                [Spit(steps=state.backward_steps_correction,
                      speed=speed)])

    def __finish_placing_sum(self, state: PlaceSumSagaState) -> Tuple[PlaceSumSagaState, List[Effect]]:
        if state.incubation_time != 0:
            return self.__incubate(state)
        if state.stabilization_time != 0:
            return self.__stabilize(state)
        return self.__sum_placed(state)

    def __stabilize(self, state: PlaceSumSagaState) -> Tuple[PlaceSumSagaState, List[Effect]]:
        return replace(state, stage=PlaceSumSagaStages.STABILIZING), [
            ScheduleEvent(seconds_later=state.stabilization_time,
                          event=StabilizationTimeExpired(reading_id=state.reading_id),
                          key=state.reading_id.serialize()
                          ),
            StartStabilizing(reading_id=state.reading_id, duration=state.stabilization_time)]

    def __incubate(self, state: PlaceSumSagaState) -> Tuple[PlaceSumSagaState, List[Effect]]:
        return replace(state, stage=PlaceSumSagaStages.INCUBATING), [
            ScheduleEvent(seconds_later=state.incubation_time,
                          event=IncubationTimeExpired(reading_id=state.reading_id),
                          key=state.reading_id.serialize()
                          ),
            StartIncubating(reading_id=state.reading_id, duration=state.incubation_time)
        ]

    def __sum_placed(self, state: PlaceSumSagaState):
        return PlaceSumSagaState(), [SUMReadyToMeasure(reading_id=state.reading_id)]
