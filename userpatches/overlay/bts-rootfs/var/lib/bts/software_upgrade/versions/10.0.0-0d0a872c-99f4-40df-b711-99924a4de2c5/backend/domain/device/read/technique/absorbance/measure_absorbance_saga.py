import dataclasses
from dataclasses import dataclass, field
from enum import Enum
from typing import Tuple, List, Optional, Union

from injector import inject
from polypie import polymorphic

from common.cqrs.effects import Effect
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.time.clock.domain.clock import Clock
from domain.device.parameters.device_parameters import fetch_wavelength_info
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.device.new_bichromatic_light_reading_available import NewBichromaticLightReadingAvailable
from domain.device.read.device.new_dark_reading_available import NewDarkReadingAvailable
from domain.device.read.device.new_light_reading_available import NewLightReadingAvailable
from domain.device.read.device.perform_bichromatic_reading import PerformBichromaticReading
from domain.device.read.device.perform_bidark_reading_command import PerformBiDarkReading
from domain.device.read.device.perform_dark_reading_command import PerformDarkReading
from domain.device.read.device.perform_reading_command import PerformMonochromaticReading
from domain.device.read.technique.absorbance.calculators.absorbance_calculation_error import AbsorbanceCalculationError
from domain.device.read.technique.absorbance.calculators.could_not_calculate_absorbance import \
    CouldNotCalculateAbsorbance
from domain.device.read.technique.absorbance.calculators.single_point_absorbance_calculator import \
    SinglePointAbsorbanceCalculator
from domain.device.read.technique.absorbance.commands.cancel_absorbance_measure import CancelAbsorbanceMeasure
from domain.device.read.technique.absorbance.commands.measure_absorbance import MeasureAbsorbance
from domain.device.read.technique.absorbance.commands.measure_absorbance_baseline import MeasureAbsorbanceBaseline
from domain.device.read.technique.absorbance.commands.reset_absorbance_process import ResetAbsorbanceProcess
from domain.device.read.technique.absorbance.entities.absorbance_reading_parameters import AbsorbanceReadingParameters
from domain.device.read.technique.absorbance.events.absorbance_baseline_measured import AbsorbanceBaselineMeasured
from domain.device.read.technique.absorbance.events.absorbance_measure_cancelled import AbsorbanceMeasureCancelled
from domain.device.read.technique.absorbance.events.absorbance_measure_started import AbsorbanceMeasureStarted
from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.baseline.baseline_calibrated import BaselineCalibrated
from domain.device.read.technique.baseline.bichromatic_baseline_calibrated import BiChromaticBaselineCalibrated
from domain.device.read.technique.baseline.calibrate_baseline import CalibrateBaseline
from domain.device.read.technique.baseline.calibrate_bichromatic_baseline import CalibrateBichromaticBaseline
from domain.device.read.technique.baseline.could_not_calibrate_baseline import CouldNotCalibrateBaseline
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.kinetic.start_sampling import StartSampling
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.concentration.technique.technique_started import TechniqueStarted
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.read.technique.sum_placing.stabilization_time_expired import StabilizationTimeExpired
from domain.device.read.technique.sum_placing.start_stabilizing import StartStabilizing
from domain.device.read.technique.sum_placing.sum_placed import SUMPlaced
from domain.device.read.technique.sum_placing.sum_removed import SUMRemoved
from domain.device.read.technique.sum_placing.waiting_for_sum import WaitingForSum
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.temperature.events.temperature_stabilized import TemperatureStabilized
from domain.measure.absorbance.absorbance import Absorbance
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.checks import check_baseline_reading
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId


class MeasureAbsorbanceSagaStages(Enum):
    FREE = 'FREE'
    WAITING_TO_REACH_TEMPERATURE = 'WAITING_TO_REACH_TEMPERATURE'
    WAITING_FOR_SUM = 'WAITING_FOR_SUM'
    SIPPING_SAMPLE = 'SIPPING'
    STABILIZING = 'STABILIZING'
    WAITING_TO_REMOVE_SUM = 'WAITING_TO_REMOVE_SUM'
    PLACING_SAMPLE = 'PLACING_SAMPLE'
    CALIBRATING_BASELINE = 'CALIBRATING_BASELINE'
    WAITING_FOR_READING = 'WAITING_FOR_READING'
    READY_FOR_SAMPLING = 'READY_FOR_SAMPLING'
    WAITING_FOR_SAMPLE = 'WAITING_FOR_SAMPLE'
    READING_DARKNESS = 'READING_DARKNESS'


@dataclass(frozen=True)
class MeasureAbsorbanceSagaState:
    absorbance_calculator: Optional[SinglePointAbsorbanceCalculator] = field(default=None)
    sum_type: Optional[ReadingType] = field(default=None)
    sum_reading_id: Optional[ReadingId] = field(default=None)
    reading_parameters: Optional[Union[LedReadingParameters, BiChromaticReadingParameters]] = field(default=None)
    measure_parameters: Optional[AbsorbanceReadingParameters] = field(default=None)
    stage: Optional[MeasureAbsorbanceSagaStages] = field(default=MeasureAbsorbanceSagaStages.FREE)
    sample_id: Union[SampleId, None] = field(default=None)


class MeasureAbsorbanceSaga:
    @inject
    def __init__(self, device_parameters_provider: DeviceParametersProvider, clock: Clock):
        self.clock = clock
        self.device_parameters_provider = device_parameters_provider

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, command: MeasureAbsorbanceBaseline):
        initialized_state = dataclasses.replace(state,
                                                absorbance_calculator=SinglePointAbsorbanceCalculator(),
                                                measure_parameters=command.parameters,
                                                sum_type=ReadingType.ABSORBANCE_BASELINE,
                                                sum_reading_id=command.reading_id)
        return (
            dataclasses.replace(initialized_state, stage=MeasureAbsorbanceSagaStages.WAITING_TO_REACH_TEMPERATURE),
            [AbsorbanceMeasureStarted(),
             SetSampleTemperature(temperature=command.parameters.temperature)]
        )

    # Fixme This should be merged with CancelAbsorbanceMeasure
    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: ResetAbsorbanceProcess):
        has_baseline = (state.absorbance_calculator.baseline is not None
                        and state.absorbance_calculator.dark is not None)
        stage = MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE if has_baseline else MeasureAbsorbanceSagaStages.FREE
        return dataclasses.replace(state, stage=stage, sample_id=None), [
            AbsorbanceMeasureCancelled(state.sum_reading_id),
            CancelScheduledEvents(key=state.sum_reading_id.serialize())]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, __: TechniqueStarted):
        return MeasureAbsorbanceSagaState(), [
            CancelScheduledEvents(key=state.sum_reading_id.serialize())] if state.sum_reading_id is not None else []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, command: MeasureAbsorbance):
        if state.stage == MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE:
            return (dataclasses.replace(state,
                                        stage=MeasureAbsorbanceSagaStages.WAITING_TO_REACH_TEMPERATURE,
                                        sum_type=ReadingType.ABSORBANCE_SAMPLE,
                                        sum_reading_id=command.reading_id,
                                        sample_id=command.sample_id),
                    [SetSampleTemperature(temperature=command.parameters.temperature)])
        else:
            raise RuntimeError(f"Stage Action combination not valid: {state.stage}-> {command}")

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: TemperatureStabilized) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.WAITING_TO_REACH_TEMPERATURE and \
                state.measure_parameters.temperature == effect.user_desired_temperature:
            return dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.WAITING_FOR_SUM), [WaitingForSum()]
        elif state.stage == MeasureAbsorbanceSagaStages.WAITING_TO_REACH_TEMPERATURE and \
                state.measure_parameters.temperature != effect.user_desired_temperature:
            return state, [SetSampleTemperature(temperature=state.measure_parameters.temperature)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: SUMPlaced) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage != MeasureAbsorbanceSagaStages.WAITING_FOR_SUM:
            return state, []
        device_parameters = self.device_parameters_provider.provide()
        steps_to_sip = device_parameters.steps_by_10_ul * state.measure_parameters.sample_volume / 10
        speed = device_parameters.sipping_speed
        return dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.SIPPING_SAMPLE), [
            Sip(steps=int(steps_to_sip), speed=speed)]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: PumpingDone) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.SIPPING_SAMPLE:
            return dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.WAITING_TO_REMOVE_SUM), []
        elif state.stage == MeasureAbsorbanceSagaStages.PLACING_SAMPLE:
            return dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.STABILIZING), [
                StartStabilizing(reading_id=state.sum_reading_id, duration=state.measure_parameters.stabilization_time),
                ScheduleEvent(
                    seconds_later=state.measure_parameters.stabilization_time,
                    event=StabilizationTimeExpired(reading_id=state.sum_reading_id),
                    key=state.sum_reading_id.serialize()
                )]
        return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: StabilizationTimeExpired) -> (
            Tuple)[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.STABILIZING:
            if state.sum_type == ReadingType.ABSORBANCE_BASELINE:
                new_state = self._set_initial_reading_info(state)
                return (dataclasses.replace(new_state, stage=MeasureAbsorbanceSagaStages.CALIBRATING_BASELINE),
                        [StartSampling(reading_id=state.sum_reading_id), self._calibrate_baseline(new_state)])
            elif state.sum_type == ReadingType.ABSORBANCE_SAMPLE:
                new_state = dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.READING_DARKNESS)
                return new_state, [self._measure_darkness(new_state)]
        else:
            return state, [StartSampling(reading_id=state.sum_reading_id)]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: BaselineCalibrated) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.CALIBRATING_BASELINE:
            new_state = dataclasses.replace(self.__set_baseline_parameters(state, effect.parameters),
                                            stage=MeasureAbsorbanceSagaStages.READING_DARKNESS)
            return new_state, [self._measure_darkness(new_state)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: BiChromaticBaselineCalibrated) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.CALIBRATING_BASELINE:
            new_state = dataclasses.replace(self.__set_baseline_parameters(state, effect.parameters),
                                            stage=MeasureAbsorbanceSagaStages.READING_DARKNESS)
            return new_state, [self._measure_darkness(new_state)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: NewDarkReadingAvailable) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage == MeasureAbsorbanceSagaStages.READING_DARKNESS:
            if state.sum_type == ReadingType.ABSORBANCE_BASELINE:
                new_state = dataclasses.replace(
                    state,
                    absorbance_calculator=state.absorbance_calculator.add_dark(effect.reading),
                    stage=MeasureAbsorbanceSagaStages.WAITING_FOR_READING)
                return new_state, [self._create_reading_command(new_state)]
            elif state.sum_type == ReadingType.ABSORBANCE_SAMPLE:
                new_state = dataclasses.replace(
                    state,
                    absorbance_calculator=state.absorbance_calculator.add_sample_dark(effect.reading),
                    stage=MeasureAbsorbanceSagaStages.WAITING_FOR_READING)
                return new_state, [StartSampling(reading_id=state.sum_reading_id), self._create_reading_command(state)]
            else:
                raise RuntimeError(f"Stage Action combination not valid: {state.stage}-> {effect}")
        else:
            return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: SUMRemoved) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage != MeasureAbsorbanceSagaStages.WAITING_TO_REMOVE_SUM:
            return state, []
        device_parameters = self.device_parameters_provider.provide()
        steps_until_cuvette_minus_sample_reserve = device_parameters.steps_until_cuvette
        speed = device_parameters.sipping_speed
        return dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.PLACING_SAMPLE), [
            Sip(steps=int(steps_until_cuvette_minus_sample_reserve), speed=speed)]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: NewLightReadingAvailable) \
            -> Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        try:
            if state.stage == MeasureAbsorbanceSagaStages.WAITING_FOR_READING:
                return self._handle_new_light_reading(state, effect)
            else:
                return state, []
        except AbsorbanceCalculationError as e:
            return state, [CouldNotCalculateAbsorbance(integration_time=e.integration_time,
                                                       led_intensity=e.led_intensity,
                                                       led_number=e.led_number,
                                                       reading_id=state.sum_reading_id,
                                                       possible_diagnose=e.possible_diagnose,
                                                       main_photodiode_value=e.main_photodiode_value,
                                                       reference_photodiode_value=e.reference_photodiode_value
                                                       )]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: NewBichromaticLightReadingAvailable) \
            -> Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        try:
            if state.stage == MeasureAbsorbanceSagaStages.WAITING_FOR_READING:
                return self._handle_new_light_reading(state, effect)
            else:
                return state, []
        except AbsorbanceCalculationError as e:
            return state, [CouldNotCalculateAbsorbance(integration_time=e.integration_time,
                                                       led_intensity=e.led_intensity,
                                                       led_number=e.led_number,
                                                       reading_id=state.sum_reading_id,
                                                       possible_diagnose=e.possible_diagnose,
                                                       main_photodiode_value=e.main_photodiode_value,
                                                       reference_photodiode_value=e.reference_photodiode_value
                                                       )]

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, _: CancelAbsorbanceMeasure) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if state.stage != MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE or \
                state.stage != MeasureAbsorbanceSagaStages.FREE:
            if state.sum_type == ReadingType.ABSORBANCE_SAMPLE:
                return (
                    dataclasses.replace(state, stage=MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE, sample_id=None),
                    [CancelScheduledEvents(key=state.sum_reading_id.serialize()),
                     AbsorbanceMeasureCancelled(reading_id=state.sum_reading_id)]
                )
            else:
                reading_id = state.sum_reading_id
                # FIXME: patch to do not throw an exception when calibrating all wavelengths
                if not state.sum_reading_id:
                    reading_id = ReadingId()
                return MeasureAbsorbanceSagaState(), [CancelScheduledEvents(key=reading_id.serialize()),
                                                      AbsorbanceMeasureCancelled(reading_id=reading_id)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: MeasureAbsorbanceSagaState, effect: CouldNotCalibrateBaseline) -> \
            Tuple[MeasureAbsorbanceSagaState, List[Effect]]:
        if self.__is_not_my_reading(state.sum_reading_id, effect.reading_id):
            return state, []
        return MeasureAbsorbanceSagaState(), []

    def _create_reading_command(self, state) -> Union[PerformMonochromaticReading, PerformBichromaticReading]:
        if state.measure_parameters.reading_mode == ReadingMode.MONOCHROMATIC:
            return PerformMonochromaticReading(parameters=state.reading_parameters,
                                               type=state.sum_type,
                                               reading_id=state.sum_reading_id)

        else:
            return PerformBichromaticReading(main=state.reading_parameters.main,
                                             reference=state.reading_parameters.reference,
                                             type=state.sum_type,
                                             reading_id=state.sum_reading_id
                                             )

    def _measure_darkness(self, state) -> Union[PerformDarkReading, PerformBiDarkReading]:
        if state.measure_parameters.reading_mode == ReadingMode.MONOCHROMATIC:
            return PerformDarkReading(integration_time=state.reading_parameters.integration_time,
                                      reading_id=state.sum_reading_id)

        else:
            return PerformBiDarkReading(main_integration_time=state.reading_parameters.main.integration_time,
                                        reference_integration_time=state.reading_parameters.reference.integration_time,
                                        reading_id=state.sum_reading_id
                                        )

    def _set_initial_reading_info(self, state):
        device_parameters = self.device_parameters_provider.provide()
        if state.measure_parameters.reading_mode == ReadingMode.MONOCHROMATIC:
            main_initial_parameters = fetch_wavelength_info(state.measure_parameters.main_wavelength,
                                                            device_parameters.led_setup)
            new_state = dataclasses.replace(state,
                                            reading_parameters=main_initial_parameters)
            return new_state
        elif state.measure_parameters.reading_mode == ReadingMode.BICHROMATIC:
            main_initial_parameters = fetch_wavelength_info(state.measure_parameters.main_wavelength,
                                                            device_parameters.led_setup)
            reference_initial_parameters = fetch_wavelength_info(state.measure_parameters.reference_wavelength,
                                                                 device_parameters.led_setup)
            new_state = dataclasses.replace(state,
                                            reading_parameters=BiChromaticReadingParameters(
                                                main=main_initial_parameters, reference=reference_initial_parameters))
            return new_state
        else:
            raise RuntimeError('Reading mode not set')

    def _calibrate_baseline(self, state: MeasureAbsorbanceSagaState):
        if state.measure_parameters.reading_mode == ReadingMode.MONOCHROMATIC:
            return CalibrateBaseline(reading_id=state.sum_reading_id,
                                     parameters=state.reading_parameters)
        else:
            return CalibrateBichromaticBaseline(reading_id=state.sum_reading_id,
                                                main=state.reading_parameters.main,
                                                reference=state.reading_parameters.reference)

    def _handle_new_light_reading(self, state: MeasureAbsorbanceSagaState,
                                  effect: Union[NewLightReadingAvailable, NewBichromaticLightReadingAvailable]):
        if effect.type != ReadingType.ABSORBANCE_BASELINE and effect.type != ReadingType.ABSORBANCE_SAMPLE:
            return state, []

        if state.sum_type == ReadingType.ABSORBANCE_BASELINE:
            check_baseline_reading(effect.reading)
            return dataclasses.replace(state,
                                       absorbance_calculator=state.absorbance_calculator.add_baseline(
                                           effect.reading),
                                       stage=MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE,
                                       ), [AbsorbanceBaselineMeasured(reading_id=state.sum_reading_id)]
        elif state.sum_type == ReadingType.ABSORBANCE_SAMPLE:
            absorbance = state.absorbance_calculator.add_sample(effect.reading).calculate()
            return (
                dataclasses.replace(state,
                                    sample_id=None,
                                    stage=MeasureAbsorbanceSagaStages.WAITING_FOR_SAMPLE),
                [AbsorbanceMeasured(absorbance_value=absorbance,
                                    reading_id=state.sum_reading_id,
                                    valid=self.__absorbance_within_device_limits(absorbance),
                                    sample_id=state.sample_id,
                                    parameters=state.reading_parameters,
                                    absorbance_reading_parameters=state.measure_parameters,
                                    occurred_at=self.clock.now())]
            )
        else:
            raise RuntimeError(f"Stage Action combination not valid: {state.stage}-> {effect}")

    def __absorbance_within_device_limits(self, absorbance: Absorbance) -> bool:
        return -0.2 <= absorbance.value <= 3.5

    def __set_baseline_parameters(self, state: MeasureAbsorbanceSagaState,
                                  parameters: Union[LedReadingParameters, BiChromaticReadingParameters]):
        return dataclasses.replace(state, reading_parameters=parameters)

    def __is_not_my_reading(self, my_reading_id, incoming_reading_id):
        return my_reading_id != incoming_reading_id
