import dataclasses
import traceback
from dataclasses import dataclass, field
from enum import Enum
from typing import Tuple, List, Union

from injector import inject
from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.time.clock.domain.clock import Clock
from domain.device.cuvette_type import CuvetteType
from domain.device.parameters.device_parameters import fetch_wavelength_info
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.device.beep import Beep
from domain.device.read.device.led_reading_saga import NewDarkReadingAvailable
from domain.device.read.device.new_bichromatic_light_reading_available import NewBichromaticLightReadingAvailable
from domain.device.read.device.new_light_reading_available import NewLightReadingAvailable
from domain.device.read.device.perform_bichromatic_reading import PerformBichromaticReading
from domain.device.read.device.perform_bidark_reading_command import PerformBiDarkReading
from domain.device.read.device.perform_dark_reading_command import PerformDarkReading
from domain.device.read.device.perform_reading_command import PerformMonochromaticReading
from domain.device.read.technique.absorbance.calculators.absorbance_calculation_error import AbsorbanceCalculationError
from domain.device.read.technique.absorbance.calculators.could_not_calculate_absorbance import \
    CouldNotCalculateAbsorbance
from domain.device.read.technique.absorbance.events.absorbance_measure_started import AbsorbanceMeasureStarted
from domain.device.read.technique.baseline.baseline_calibrated import BaselineCalibrated
from domain.device.read.technique.baseline.bichromatic_baseline_calibrated import BiChromaticBaselineCalibrated
from domain.device.read.technique.baseline.calibrate_baseline import CalibrateBaseline
from domain.device.read.technique.baseline.calibrate_bichromatic_baseline import CalibrateBichromaticBaseline
from domain.device.read.technique.baseline.could_not_calibrate_baseline import CouldNotCalibrateBaseline
from domain.device.read.technique.concentration.baseline.baseline import Baseline
from domain.device.read.technique.concentration.baseline.measure_concentration_baseline import \
    MeasureConcentrationBaseline
from domain.device.read.technique.concentration.blank.blank import Blank
from domain.device.read.technique.concentration.blank.measure_concentration_blank import MeasureConcentrationBlank
from domain.device.read.technique.concentration.blank.measure_concentration_blank_replica import \
    MeasureConcentrationBlankReplica
from domain.device.read.technique.concentration.calibration.calibration import Calibration
from domain.device.read.technique.concentration.calibration.measure_concentration_calibration import \
    MeasureConcentrationCalibration
from domain.device.read.technique.concentration.calibration.measure_concentration_calibration_replica import \
    MeasureConcentrationCalibrationReplica
from domain.device.read.technique.concentration.quality_control.measure_concentration_quality_control import \
    MeasureQualityControl
from domain.device.read.technique.concentration.quality_control.quality_control import QualityControl
from domain.device.read.technique.concentration.sample.measure_concentration_sample import MeasureConcentrationSample
from domain.device.read.technique.concentration.sample.measure_concentration_sample_replica import \
    MeasureConcentrationSampleReplica
from domain.device.read.technique.concentration.sample.sample import Sample
from domain.device.read.technique.concentration.technique.cancel_concentration_measure import CancelConcentrationMeasure
from domain.device.read.technique.concentration.technique.concentration_measure_cancelled import \
    ConcentrationMeasureCancelled
from domain.device.read.technique.concentration.technique.kinetic.end_sampling import EndSampling
from domain.device.read.technique.concentration.technique.kinetic.start_sampling import StartSampling
from domain.device.read.technique.concentration.technique.kinetic.time_between_kinetic_readings_expired import \
    TimeBetweenKineticReadingsExpired
from domain.device.read.technique.concentration.technique.remove_concentration_replica import RemoveConcentrationReplica
from domain.device.read.technique.concentration.technique.reset_to_ready_for_sampling import ResetToReadyForSampling
from domain.device.read.technique.concentration.technique.start_technique import StartTechnique
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition_carryover import \
    TechniqueDefinitionCarryover
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode, MeasureTypes, \
    EnabledDisabledTypes
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository
from domain.device.read.technique.concentration.technique.technique_started import TechniqueStarted
from domain.device.read.technique.sum_placing.place_sum import PlaceSum
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.sum_ready_to_measure import SUMReadyToMeasure
from domain.device.settings.settings_repository import DeviceSettingsRepository
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.dark_reading import DarkReading

logger = get_logger(__name__)


class ConcentrationTechniqueStages(Enum):
    READING_DARKNESS = 'READING_DARKNESS'
    CALIBRATING_BASELINE = 'CALIBRATING_BASELINE'
    INITIATED = 'INITIATED'
    READY_FOR_SAMPLING = 'READY_FOR_SAMPLING'
    PLACING_SAMPLE = 'PLACING_SAMPLE'
    WAITING_FOR_READING = 'WAITING_FOR_READING'


@dataclass(frozen=True)
class ConcentrationTechniqueState:
    baseline: Baseline = field(default=None)
    dark_reading: DarkReading = field(default=None)
    current_technique_definition: TechniqueDefinition = field(default=None)
    sum: Union[Sample, Calibration, QualityControl, Blank, Baseline] = field(default=None)
    stage: ConcentrationTechniqueStages = field(default=None)

    @staticmethod
    def reset():
        return ConcentrationTechniqueState()


class ConcentrationTechnique:
    @inject
    def __init__(self,
                 technique_definitions_repository: TechniqueDefinitionsRepository,
                 device_settings: DeviceSettingsRepository,
                 device_parameters_provider: DeviceParametersProvider,
                 technique_parameters: TechniqueParametersRepository,
                 clock: Clock):
        self.clock = clock
        self.technique_parameters = technique_parameters
        self.device_parameters_provider = device_parameters_provider
        self.technique_definitions_repository = technique_definitions_repository
        self.device_settings = device_settings

    @polymorphic
    def handle(self, _: ConcentrationTechniqueState, command: StartTechnique) -> \
            Tuple[ConcentrationTechniqueState, List[TechniqueStarted]]:
        technique_definition = self.technique_definitions_repository.by_id(command.technique_id)
        return ConcentrationTechniqueState(stage=ConcentrationTechniqueStages.INITIATED,
                                           current_technique_definition=technique_definition,
                                           ), [TechniqueStarted(command.technique_id)]

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, _: ResetToReadyForSampling) -> \
            Tuple[ConcentrationTechniqueState, List[CancelScheduledEvents]]:
        if state.stage in [ConcentrationTechniqueStages.READY_FOR_SAMPLING,
                           ConcentrationTechniqueStages.PLACING_SAMPLE,
                           ConcentrationTechniqueStages.WAITING_FOR_READING]:
            return dataclasses.replace(state, stage=ConcentrationTechniqueStages.READY_FOR_SAMPLING), [
                CancelScheduledEvents(key=state.sum.reading_id.serialize())
            ]
        else:
            raise RuntimeError(f"Can not reset measure from current state: {state}")

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationBaseline) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        parameters = self.__fetch_baseline_parameters(state)
        baseline = Baseline(self.clock, reading_id=command.reading_id, parameters=parameters)
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=baseline,
                                        baseline=baseline)
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationSample) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure sample without a baseline. Current state: {state}")
        technique_definition = self.technique_definitions_repository.by_id(command.technique_id)
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=Sample(baseline=state.baseline,
                                                   clock=self.clock,
                                                   dark=state.dark_reading,
                                                   definition=technique_definition,
                                                   parameters=self.technique_parameters.search_by_id(
                                                       state.current_technique_definition.id),
                                                   procedure_id=command.procedure_id,
                                                   reading_id=command.reading_id,
                                                   sample_id=command.sample_id,
                                                   operator_id=command.operator_id))
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationSampleReplica) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure sample replica without a baseline. Current state: {state}")
        if state.sum.procedure_id != command.procedure_id:
            raise RuntimeError(f"Can not change procedureId with a replica: current:{state.sum.procedure_id} "
                               f"new: {command.procedure_id}")
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=state.sum.add_replica(reading_id=command.reading_id), )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationCalibration) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure calibration without a baseline. Current state: {state}")
        technique_definition = self.technique_definitions_repository.by_id(command.technique_id)
        if type(state.sum) is Calibration and state.sum.procedure_id == command.procedure_id:
            sum = state.sum.add_replica(command.reading_id, command.calibration_point)
        else:
            sum = Calibration(baseline=state.baseline,
                              dark=state.dark_reading,
                              definition=technique_definition,
                              parameters=self.technique_parameters.search_by_id(state.current_technique_definition.id),
                              procedure_id=command.procedure_id,
                              reading_id=command.reading_id,
                              calibration_point=command.calibration_point,
                              clock=self.clock,
                              operator_id=command.operator_id)

        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE, sum=sum, )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationCalibrationReplica) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure calibration replica without a baseline. Current state: {state}")
        if state.sum.procedure_id != command.procedure_id:
            raise RuntimeError(f"Can not change procedureId with a replica: current:{state.sum.procedure_id} "
                               f"new: {command.procedure_id}")
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=state.sum.add_replica(reading_id=command.reading_id,
                                                                  calibration_point=command.calibration_point), )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureQualityControl) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure a quality Control without a baseline. Current state: {state}")
        technique_definition = self.technique_definitions_repository.by_id(command.technique_id)
        if type(state.sum) is Calibration and state.sum.procedure_id == command.procedure_id:
            sum = state.sum.add_replica(command.reading_id, command.level)
        else:
            sum = QualityControl(baseline=state.baseline,
                                 dark=state.dark_reading,
                                 definition=technique_definition,
                                 parameters=self.technique_parameters.search_by_id(
                                     state.current_technique_definition.id),
                                 procedure_id=command.procedure_id,
                                 reading_id=command.reading_id,
                                 level=command.level,
                                 clock=self.clock,
                                 operator_id=command.operator_id)

        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE, sum=sum, )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationBlank) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure reagent blank without a baseline. Current state: {state}")
        technique_definition = self.technique_definitions_repository.by_id(command.technique_id)
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=Blank(baseline=state.baseline,
                                                  dark=state.dark_reading,
                                                  definition=technique_definition,
                                                  procedure_id=command.procedure_id,
                                                  reading_id=command.reading_id,
                                                  clock=self.clock,
                                                  operator_id=command.operator_id), )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: MeasureConcentrationBlankReplica) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage != ConcentrationTechniqueStages.READY_FOR_SAMPLING:
            raise RuntimeError(f"Can not measure reagent blank replica without a baseline. Current state: {state}")
        if state.sum.procedure_id != command.procedure_id:
            raise RuntimeError(f"Can not change procedureId with a replica: current:{state.sum.procedure_id} "
                               f"new: {command.procedure_id}")
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.PLACING_SAMPLE,
                                        sum=state.sum.add_replica(command.reading_id), )
        return new_state, self.__place_sum(new_state)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, command: RemoveConcentrationReplica) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if type(state.sum) is None:
            raise RuntimeError('Can not remove a replica without a SUM')
        new_sum, effects = state.sum.remove_replica(command.reading_id)

        return dataclasses.replace(state, sum=new_sum), effects

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, _: SUMReadyToMeasure) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage == ConcentrationTechniqueStages.PLACING_SAMPLE:
            if state.sum.reading_type == ReadingType.BASELINE:
                return (dataclasses.replace(state, stage=ConcentrationTechniqueStages.CALIBRATING_BASELINE),
                        [self.__calibrate_baseline(state)]
                        )
            else:
                new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.READING_DARKNESS)
                return new_state, [self.__measure_darkness(new_state)]
        if state.stage == ConcentrationTechniqueStages.WAITING_FOR_READING:
            return state, self.__perform_reading(state)
        else:
            return state, []

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, _: AbsorbanceMeasureStarted):
        return ConcentrationTechniqueState(), [
            CancelScheduledEvents(key=state.sum.reading_id.serialize())] if state.sum is not None else []

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, _: CancelConcentrationMeasure) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.baseline is not None:
            return (self.__ready_for_sampling(state),
                    [CancelScheduledEvents(key=state.sum.reading_id.serialize()),
                     ConcentrationMeasureCancelled(reading_id=state.sum.reading_id)]
                    )
        else:
            return ConcentrationTechniqueState(), [CancelScheduledEvents(key=state.sum.reading_id.serialize())]

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, _: TimeBetweenKineticReadingsExpired) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.READING_DARKNESS)
        return new_state, [self.__measure_darkness(new_state)]

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: BaselineCalibrated) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage == ConcentrationTechniqueStages.CALIBRATING_BASELINE:
            new_state = dataclasses.replace(state, stage=ConcentrationTechniqueStages.READING_DARKNESS,
                                            baseline=state.baseline.set_reading_parameters(effect.parameters),
                                            sum=state.sum.set_reading_parameters(effect.parameters))
            return new_state, [self.__measure_darkness(new_state)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: BiChromaticBaselineCalibrated) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage == ConcentrationTechniqueStages.CALIBRATING_BASELINE:
            new_state = dataclasses.replace(state,
                                            stage=ConcentrationTechniqueStages.READING_DARKNESS,
                                            baseline=state.baseline.set_reading_parameters(effect.parameters),
                                            sum=state.sum.set_reading_parameters(effect.parameters))
            return new_state, [self.__measure_darkness(new_state)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: NewDarkReadingAvailable) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.stage == ConcentrationTechniqueStages.READING_DARKNESS:
            if state.sum.reading_type == ReadingType.BASELINE:
                new_state = dataclasses.replace(state, dark_reading=effect.reading)
                return (dataclasses.replace(new_state, stage=ConcentrationTechniqueStages.WAITING_FOR_READING),
                        self.__perform_reading(new_state)
                        )
            else:
                sum = state.sum.add_sample_dark(effect.reading)
                effects = self.__perform_reading(state)
                if self.__is_multiple_reading_measure(state):
                    effects += [StartSampling(reading_id=state.sum.reading_id)]
                return dataclasses.replace(state,
                                           sum=sum,
                                           stage=ConcentrationTechniqueStages.WAITING_FOR_READING), effects
        else:
            return state, []

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: NewLightReadingAvailable) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        return self.__handle_reading(state, effect)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: NewBichromaticLightReadingAvailable) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        return self.__handle_reading(state, effect)

    @polymorphic
    def handle(self, state: ConcentrationTechniqueState, effect: CouldNotCalibrateBaseline) -> \
            Tuple[ConcentrationTechniqueState, List[Effect]]:
        if state.sum is not None and state.sum.reading_id == effect.reading_id:
            return ConcentrationTechniqueState(), []
        else:
            return state, []

    def __place_sum(self, state: ConcentrationTechniqueState):
        if type(state.sum) is Baseline:
            stabilization_time = 0
            incubation_time = 0
            carryover_movement = False
            forward_steps_correction = 0
            backward_steps_correction = 0
        else:
            stabilization_time = state.current_technique_definition.stabilization_time
            incubation_time = state.current_technique_definition.incubation_time
            cuvette_carryover = self.__get_technique_cuvette_carryover(state)
            carryover_movement = cuvette_carryover.carryover_movement == EnabledDisabledTypes.ENABLED
            forward_steps_correction = cuvette_carryover.forward_steps_correction
            backward_steps_correction = cuvette_carryover.backward_steps_correction

        return [PlaceSum(reading_id=state.sum.reading_id,
                         sample_volume=state.current_technique_definition.sample_volume,
                         temperature=state.current_technique_definition.temperature,
                         stabilization_time=stabilization_time,
                         incubation_time=incubation_time,
                         cuvette_type=CuvetteType(state.current_technique_definition.cuvette_type),
                         carryover_movement=carryover_movement,
                         forward_steps_correction=forward_steps_correction,
                         backward_steps_correction=backward_steps_correction)]

    def __get_technique_cuvette_carryover(self, state: ConcentrationTechniqueState) -> TechniqueDefinitionCarryover:
        settings = self.device_settings.get()
        cuvette_carryover = state.current_technique_definition.cuvette_carryover.get(settings.flow_cell_cuvette)
        if cuvette_carryover is None:
            cuvette_carryover = TechniqueDefinitionCarryover(carryover_movement=EnabledDisabledTypes.DISABLED,
                                                             forward_steps_correction=0,
                                                             backward_steps_correction=0)
        return cuvette_carryover

    def __fetch_baseline_parameters(self, state):
        if state.stage != ConcentrationTechniqueStages.INITIATED:
            raise RuntimeError(f"Can not measure baseline without being initiated. Current state: {state}")
        device_parameters = self.device_parameters_provider.provide()
        if state.current_technique_definition.reading_mode == ReadingMode.MONOCHROMATIC:
            parameters = fetch_wavelength_info(state.current_technique_definition.reading_wavelength,
                                               device_parameters.led_setup)
        elif state.current_technique_definition.reading_mode == ReadingMode.BICHROMATIC:
            parameters = BiChromaticReadingParameters(
                main=fetch_wavelength_info(state.current_technique_definition.reading_wavelength,
                                           device_parameters.led_setup),
                reference=fetch_wavelength_info(
                    state.current_technique_definition.reference_reading_wavelength, device_parameters.led_setup)
            )
        else:
            raise RuntimeError(
                f'Concentration Technique reading mode not set: {state.current_technique_definition}')
        return parameters

    def __ready_for_sampling(self, state):
        return dataclasses.replace(state, stage=ConcentrationTechniqueStages.READY_FOR_SAMPLING)

    def __measure_darkness(self, state: ConcentrationTechniqueState):
        if state.sum.reading_type == ReadingType.BASELINE:
            return self.__measure_darkness_baseline(state)
        return self.__measure_darkness_other_baseline(state)

    @staticmethod
    def __measure_darkness_baseline(state: ConcentrationTechniqueState):
        if state.current_technique_definition.reading_mode == ReadingMode.MONOCHROMATIC:
            return PerformDarkReading(
                reading_id=state.sum.reading_id,
                integration_time=state.sum.parameters.integration_time)
        else:
            return PerformBiDarkReading(
                reading_id=state.sum.reading_id,
                main_integration_time=state.sum.parameters.main.integration_time,
                reference_integration_time=state.sum.parameters.reference.integration_time)

    @staticmethod
    def __measure_darkness_other_baseline(state: ConcentrationTechniqueState):
        if state.current_technique_definition.reading_mode == ReadingMode.MONOCHROMATIC:
            return PerformDarkReading(
                reading_id=state.sum.reading_id,
                integration_time=state.sum.baseline.parameters.integration_time)
        else:
            return PerformBiDarkReading(
                reading_id=state.sum.reading_id,
                main_integration_time=state.sum.baseline.parameters.main.integration_time,
                reference_integration_time=state.sum.baseline.parameters.reference.integration_time)

    @staticmethod
    def __calibrate_baseline(state: ConcentrationTechniqueState):
        if state.current_technique_definition.reading_mode == ReadingMode.MONOCHROMATIC:
            return CalibrateBaseline(reading_id=state.sum.reading_id,
                                     parameters=state.sum.parameters)
        else:
            return CalibrateBichromaticBaseline(reading_id=state.sum.reading_id,
                                                main=state.sum.parameters.main,
                                                reference=state.sum.parameters.reference)

    @staticmethod
    def __perform_reading(state: ConcentrationTechniqueState) -> List[Effect]:
        effects = []
        if state.current_technique_definition.reading_mode == ReadingMode.MONOCHROMATIC:
            effects.append(PerformMonochromaticReading(parameters=state.baseline.parameters,
                                                       type=state.sum.reading_type,
                                                       reading_id=state.sum.reading_id
                                                       ))
        elif state.current_technique_definition.reading_mode == ReadingMode.BICHROMATIC:
            effects.append(PerformBichromaticReading(main=state.baseline.parameters.main,
                                                     reference=state.baseline.parameters.reference,
                                                     type=state.sum.reading_type,
                                                     reading_id=state.sum.reading_id
                                                     ))
        return effects

    def __end_reading(self, state):
        if self.__is_multiple_reading_measure(state):
            return [EndSampling(reading_id=state.sum.reading_id), Beep()]
        else:
            return []

    def __handle_reading(self, state: ConcentrationTechniqueState,
                         effect: Union[NewLightReadingAvailable, NewBichromaticLightReadingAvailable]):
        if state.stage != ConcentrationTechniqueStages.WAITING_FOR_READING:
            return state, []
        if state.sum.reading_type not in [ReadingType.BASELINE, ReadingType.SAMPLE, ReadingType.SAMPLE_REPLICA,
                                          ReadingType.CALIBRATION, ReadingType.CALIBRATION_REPLICA,
                                          ReadingType.QUALITY_CONTROL, ReadingType.QUALITY_CONTROL_REPLICA,
                                          ReadingType.BLANK, ReadingType.BLANK_REPLICA]:
            raise RuntimeError(f'Unknown reading type {state.sum.reading_type}')

        try:
            sum, effects = state.sum.add_reading(effect.reading)
            if sum.done():
                sum, effects = sum.calculate()
                effects += self.__end_reading(state)
                if state.sum.reading_type == ReadingType.BASELINE:
                    state = dataclasses.replace(state, baseline=sum)
                return dataclasses.replace(self.__ready_for_sampling(state), sum=sum), effects
            else:
                sum, effects = sum.calculate_partial()
                effects += self.__prepare_next_reading(state)
                return dataclasses.replace(state, sum=sum), effects
        except AbsorbanceCalculationError as e:
            return (self.__ready_for_sampling(state),
                    [CancelScheduledEvents(key=state.sum.reading_id.serialize()),
                     CouldNotCalculateAbsorbance(integration_time=e.integration_time,
                                                 led_intensity=e.led_intensity,
                                                 led_number=e.led_number,
                                                 reading_id=state.sum.reading_id,
                                                 possible_diagnose=e.possible_diagnose,
                                                 main_photodiode_value=e.main_photodiode_value,
                                                 reference_photodiode_value=e.reference_photodiode_value
                                                 )
                     ]
                    )
        except Exception as error:
            code = error.code if hasattr(error, 'code') else ApplicationErrorCodes.INTERNAL_ERROR
            logger.error(f"An exception occurred processing {effect}: {error}\n{traceback.format_exc()}")
            return ConcentrationTechniqueState.reset(), [ApplicationErrorOccurred(message=error.__str__(),
                                                                                  code=code,
                                                                                  effect=effect.__str__(),
                                                                                  state=state.__str__())]

    def __prepare_next_reading(self, state: ConcentrationTechniqueState) -> List[Effect]:
        if self.__is_multiple_reading_measure(state):
            if self.__needs_a_new_aspiration(state):
                cuvette_carryover = self.__get_technique_cuvette_carryover(state)
                carryover_movement = cuvette_carryover.carryover_movement == EnabledDisabledTypes.ENABLED
                return [PlaceSum(reading_id=state.sum.reading_id,
                                 sample_volume=state.current_technique_definition.sample_volume,
                                 temperature=state.current_technique_definition.temperature,
                                 stabilization_time=state.current_technique_definition.stabilization_time,
                                 incubation_time=state.current_technique_definition.incubation_time,
                                 cuvette_type=CuvetteType(state.current_technique_definition.cuvette_type),
                                 carryover_movement=carryover_movement,
                                 forward_steps_correction=cuvette_carryover.forward_steps_correction,
                                 backward_steps_correction=cuvette_carryover.backward_steps_correction)]
            else:
                return [ScheduleEvent(
                    seconds_later=state.sum.time_until_next_reading(),
                    event=TimeBetweenKineticReadingsExpired(reading_id=state.sum.reading_id),
                    key=state.sum.reading_id.serialize()
                )]
        else:
            return []

    def __is_multiple_reading_measure(self, state: ConcentrationTechniqueState):
        return (state.sum.reading_type != ReadingType.BASELINE
                and state.sum.reading_type != ReadingType.BASELINE_CALIBRATION
                and state.current_technique_definition.measure_type in [MeasureTypes.KINETIC,
                                                                        MeasureTypes.DIFFERENTIAL,
                                                                        MeasureTypes.FIXED_TIME])

    def __needs_a_new_aspiration(self, state: ConcentrationTechniqueState):
        return state.sum.time_until_next_reading() is None
