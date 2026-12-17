from dataclasses import dataclass, field, replace
from enum import Enum
from typing import List, Optional, Union, Tuple, Dict

from injector import inject
from polypie import polymorphic

from adapter.internal.device.client.device_client import DeviceClient, PumpDirections
from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from common.cqrs.error.application_error import ApplicationErrorOccurred
from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.event_scheduler.cancel_scheduled_events import CancelScheduledEvents
from common.event_scheduler.schedule_event import ScheduleEvent
from common.identity.uuidable_id import UuidableId
from common.time.clock.domain.clock import Clock
from domain.constants.leds import CalibrationAdusTarget
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.device.light_reading_timed_out import LightReadingTimedOut
from domain.device.read.device.new_bichromatic_light_reading_available import NewBichromaticLightReadingAvailable
from domain.device.read.device.new_dark_reading_available import NewDarkReadingAvailable
from domain.device.read.device.new_light_reading_available import NewLightReadingAvailable
from domain.device.read.device.new_reading import NewReading
from domain.device.read.device.perform_bichromatic_reading import PerformBichromaticReading
from domain.device.read.device.perform_bidark_reading_command import PerformBiDarkReading
from domain.device.read.device.perform_dark_reading_command import PerformDarkReading
from domain.device.read.device.perform_reading_command import PerformMonochromaticReading
from domain.device.read.technique.baseline.baseline_calibrated import BaselineCalibrated
from domain.device.read.technique.baseline.bichromatic_baseline_calibrated import BiChromaticBaselineCalibrated
from domain.device.read.technique.baseline.calibrate_baseline import CalibrateBaseline
from domain.device.read.technique.baseline.calibrate_bichromatic_baseline import CalibrateBichromaticBaseline
from domain.device.read.technique.baseline.calibrator.calibrate_to_980k import CouldNotCalibrateError
from domain.device.read.technique.baseline.calibrator.calibrate_to_variable_counts import \
    INITIAL_INTEGRATION_TIME_IN_MICROSECONDS, \
    INITIAL_LED_INTENSITY
from domain.device.read.technique.baseline.calibrator.calibrator import CalibrationMode, Calibrator
from domain.device.read.technique.baseline.could_not_calibrate_baseline import CouldNotCalibrateBaseline
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.sum_placing.pump_on_timeout import PumpOnTimeout
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.read.technique.sum_placing.sipping_started import SippingStarted
from domain.device.read.technique.sum_placing.spit import Spit
from domain.device.read.technique.sum_placing.spitting_started import SpittingStarted
from domain.device.read.technique.sum_placing.switch_pump_on_done import SwitchPumpOnDone
from domain.reading.bi_chromatic_light_reading import BiChromaticLightReading
from domain.reading.bi_dark_reading import BiDarkReading
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.checks import check_baseline_reading
from domain.reading.dark_reading_parameters import DarkReadingParameters
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.mono_dark_reading import MonoDarkReading
from domain.reading.reading_id import ReadingId
from domain.unit_types import Microsecond

MODE_NOT_SET_ERROR_MSG = 'Mode not set'

logger = get_logger(__name__)


class LEDReadingSagaStages(Enum):
    FREE = 'FREE'
    READING_MAIN = 'READING_MAIN'
    READING_REFERENCE = 'READING_REFERENCE'
    DARK_READING_MAIN = 'DARK_READING_MAIN'
    DARK_READING_REFERENCE = 'DARK_READING_REFERENCE'
    SIPPING = 'SIPPING'
    SPITTING = 'SPITTING'
    CALIBRATING_MAIN_BASELINE = 'CALIBRATING_MAIN_BASELINE'
    CALIBRATING_REFERENCE_BASELINE = 'CALIBRATING_REFERENCE_BASELINE'


@dataclass(frozen=True)
class LEDReadingSagaState:
    current_stage: LEDReadingSagaStages = field(default=LEDReadingSagaStages.FREE)
    main_reading_parameters: Optional[Union[LedReadingParameters, DarkReadingParameters]] = field(default=None)
    reference_reading_parameters: Optional[Union[LedReadingParameters, DarkReadingParameters]] = field(default=None)
    reading_id: Optional[ReadingId] = field(default=None)
    operation_id: Optional[str] = field(default=None)
    main_led_reading: Optional[Union[MonoChromaticLightReading, MonoDarkReading]] = field(default=None)
    type: Optional[ReadingType] = field(default=None)
    calibration_readings: List[MonoChromaticLightReading] = field(default_factory=list)
    calibration_sequence: Dict = field(default_factory=lambda: {})
    calibration_mode: CalibrationMode = field(default=CalibrationMode.COARSE)
    calibration_iterations: int = field(default=0)
    mode: Optional[ReadingMode] = field(default=None)
    set_pump_on_timeout_key: Optional[UuidableId] = field(default=None)

    def re_initialize_maintaining_temperature_and_pump_state(self):
        return LEDReadingSagaState(
            set_pump_on_timeout_key=self.set_pump_on_timeout_key
        )


class LEDReadingSaga:
    SECONDS_UNTIL_TEMPERATURE_SETTING_TIMEOUT = 600
    SECONDS_UNTIL_PUMP_ON_TIMEOUT = 15
    CALIBRATION_DARK_READING_INTEGRATION_TIME_IN_MICROSECONDS = 2000

    @inject
    def __init__(self,
                 client: DeviceClient,
                 calibrator: Calibrator,
                 device_parameters_provider: DeviceParametersProvider,
                 clock: Clock):
        self.calibrator = calibrator
        self.client = client
        self.parameters_provider = device_parameters_provider
        self.clock = clock
        self.set_temperature_timeout = self.SECONDS_UNTIL_TEMPERATURE_SETTING_TIMEOUT
        self.set_pump_on_timeout = self.SECONDS_UNTIL_PUMP_ON_TIMEOUT

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: PerformMonochromaticReading):
        effects = []
        self.__guard_free_state(state, effect)
        self.client.light_reading(effect.parameters.led_number,
                                  effect.parameters.intensity,
                                  effect.parameters.integration_time,
                                  effect.type)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.READING_MAIN,
                            main_reading_parameters=effect.parameters,
                            reading_id=effect.reading_id,
                            type=effect.type,
                            mode=ReadingMode.MONOCHROMATIC)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: PerformBichromaticReading):
        effects = []
        self.__guard_free_state(state, effect)
        self.client.light_reading(effect.main.led_number,
                                  effect.main.intensity,
                                  effect.main.integration_time,
                                  effect.type)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.READING_MAIN,
                            main_reading_parameters=effect.main,
                            reference_reading_parameters=effect.reference,
                            reading_id=effect.reading_id,
                            type=effect.type,
                            mode=ReadingMode.BICHROMATIC)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: PerformDarkReading):
        effects = []
        self.__guard_free_state(state, effect)
        self.__perform_a_dark_reading(effect.integration_time)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.DARK_READING_MAIN,
                            main_reading_parameters=DarkReadingParameters(integration_time=effect.integration_time),
                            mode=ReadingMode.MONOCHROMATIC,
                            reading_id=effect.reading_id)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: PerformBiDarkReading):
        effects = []
        self.__guard_free_state(state, effect)
        self.__perform_a_dark_reading(effect.main_integration_time)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.DARK_READING_MAIN,
                            main_reading_parameters=DarkReadingParameters(
                                integration_time=effect.main_integration_time),
                            reference_reading_parameters=DarkReadingParameters(
                                integration_time=effect.reference_integration_time),
                            mode=ReadingMode.BICHROMATIC,
                            reading_id=effect.reading_id)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: CalibrateBaseline):
        effects = []
        # start initial calibration stage with a dark reading to feed calibration sequence
        self.__perform_a_dark_reading(self.CALIBRATION_DARK_READING_INTEGRATION_TIME_IN_MICROSECONDS)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.CALIBRATING_MAIN_BASELINE,
                            main_reading_parameters=LedReadingParameters(
                                led_number=effect.parameters.led_number,
                                intensity=INITIAL_LED_INTENSITY,
                                integration_time=INITIAL_INTEGRATION_TIME_IN_MICROSECONDS),
                            calibration_iterations=0,
                            calibration_sequence={},
                            reading_id=effect.reading_id,
                            mode=ReadingMode.MONOCHROMATIC,
                            type=ReadingType.BASELINE_CALIBRATION)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: CalibrateBichromaticBaseline):
        effects = []
        # start initial calibration stage with a dark reading to feed calibration sequence
        self.__perform_a_dark_reading(self.CALIBRATION_DARK_READING_INTEGRATION_TIME_IN_MICROSECONDS)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.CALIBRATING_MAIN_BASELINE,
                            main_reading_parameters=LedReadingParameters(
                                led_number=effect.main.led_number,
                                intensity=INITIAL_LED_INTENSITY,
                                integration_time=INITIAL_INTEGRATION_TIME_IN_MICROSECONDS),
                            reference_reading_parameters=LedReadingParameters(
                                led_number=effect.reference.led_number,
                                intensity=INITIAL_LED_INTENSITY,
                                integration_time=INITIAL_INTEGRATION_TIME_IN_MICROSECONDS),
                            calibration_iterations=0,
                            calibration_sequence={},
                            reading_id=effect.reading_id,
                            mode=ReadingMode.BICHROMATIC,
                            type=ReadingType.BASELINE_CALIBRATION)
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: NewReading):
        if state.current_stage == LEDReadingSagaStages.READING_MAIN:
            if state.mode == ReadingMode.MONOCHROMATIC:
                effects = [NewLightReadingAvailable(
                    reading=MonoChromaticLightReading(
                        photodiode_1=effect.photodiode_1,
                        photodiode_2=effect.photodiode_2,
                        parameters=state.main_reading_parameters,
                        occurred_at=self.clock.now()
                    ),
                    type=state.type,
                    reading_id=state.reading_id
                )]
                return state.re_initialize_maintaining_temperature_and_pump_state(), \
                    effects

            elif state.mode == ReadingMode.BICHROMATIC:
                effects = []
                new_state = replace(
                    state,
                    main_led_reading=MonoChromaticLightReading(
                        photodiode_1=effect.photodiode_1,
                        photodiode_2=effect.photodiode_2,
                        parameters=state.main_reading_parameters,
                        occurred_at=self.clock.now()
                    )
                )
                self.client.light_reading(
                    state.reference_reading_parameters.led_number,
                    state.reference_reading_parameters.intensity,
                    state.reference_reading_parameters.integration_time,
                    state.type
                )
                return \
                    replace(
                        new_state,
                        current_stage=LEDReadingSagaStages.READING_REFERENCE
                    ), effects
            else:
                raise RuntimeError(MODE_NOT_SET_ERROR_MSG)
        elif state.current_stage == LEDReadingSagaStages.DARK_READING_MAIN:
            if state.mode == ReadingMode.MONOCHROMATIC:
                effects = [NewDarkReadingAvailable(
                    reading_id=state.reading_id,
                    reading=MonoDarkReading(
                        photodiode_1=effect.photodiode_1,
                        photodiode_2=effect.photodiode_2,
                        integration_time=state.main_reading_parameters.integration_time
                    )
                )]
                return state.re_initialize_maintaining_temperature_and_pump_state(), \
                    effects
            elif state.mode == ReadingMode.BICHROMATIC:
                effects = []
                new_state = replace(state, main_led_reading=MonoDarkReading(
                    photodiode_1=effect.photodiode_1,
                    photodiode_2=effect.photodiode_2,
                    integration_time=state.main_reading_parameters.integration_time
                ))
                self.__perform_a_dark_reading(state.reference_reading_parameters.integration_time)
                return (replace(new_state,
                                current_stage=LEDReadingSagaStages.DARK_READING_REFERENCE),
                        effects)
            else:
                raise RuntimeError(MODE_NOT_SET_ERROR_MSG)

        elif state.current_stage == LEDReadingSagaStages.DARK_READING_REFERENCE:
            effects = [NewDarkReadingAvailable(
                reading_id=state.reading_id,
                reading=BiDarkReading(
                    main=state.main_led_reading,
                    reference=MonoDarkReading(
                        photodiode_1=effect.photodiode_1,
                        photodiode_2=effect.photodiode_2,
                        integration_time=state.reference_reading_parameters.integration_time
                    )
                )
            )]
            return state.re_initialize_maintaining_temperature_and_pump_state(), effects
        elif state.current_stage == LEDReadingSagaStages.READING_REFERENCE:
            effects = [NewBichromaticLightReadingAvailable(
                type=state.type,
                reading=BiChromaticLightReading(
                    main=state.main_led_reading,
                    reference=MonoChromaticLightReading(
                        photodiode_1=effect.photodiode_1,
                        photodiode_2=effect.photodiode_2,
                        parameters=state.reference_reading_parameters,
                        occurred_at=self.clock.now()
                    )
                )
            )]
            return state.re_initialize_maintaining_temperature_and_pump_state(), effects

        elif state.current_stage in (LEDReadingSagaStages.CALIBRATING_MAIN_BASELINE,
                                     LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE):
            return self.__calibrate(effect, state)

        else:
            return state, []

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: LightReadingTimedOut):
        effects = [ApplicationErrorOccurred(
            message="Photometry timed out while performing a light reading.",
            code=ApplicationErrorCodes.INTERNAL_ERROR,
            effect=effect.__str__(),
            state=state.__str__()
        )]
        return state.re_initialize_maintaining_temperature_and_pump_state(), effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: Sip):
        if self.__is_pump_on(state):
            return state, []

        self.client.switch_pump_on(
            effect.steps, effect.speed, PumpDirections.SIP
        )
        set_pump_on_timeout_key = UuidableId()
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.SIPPING,
                            set_pump_on_timeout_key=set_pump_on_timeout_key)
        effects = [SippingStarted(),
                   ScheduleEvent(
                       seconds_later=self.SECONDS_UNTIL_PUMP_ON_TIMEOUT,
                       event=PumpOnTimeout(
                           direction=PumpDirections.SIP
                       ),
                       key=new_state.set_pump_on_timeout_key.serialize())
                   ]
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, effect: Spit):
        if self.__is_pump_on(state):
            return state, []

        self.client.switch_pump_on(
            effect.steps, effect.speed, PumpDirections.SPIT
        )
        set_pump_on_timeout_key = UuidableId()
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.SPITTING,
                            set_pump_on_timeout_key=set_pump_on_timeout_key)
        effects = [SpittingStarted(),
                   ScheduleEvent(
                       seconds_later=self.SECONDS_UNTIL_PUMP_ON_TIMEOUT,
                       event=PumpOnTimeout(
                           direction=PumpDirections.SPIT
                       ),
                       key=new_state.set_pump_on_timeout_key.serialize())
                   ]
        return new_state, effects

    @polymorphic
    def handle(self, state: LEDReadingSagaState, _: Union[SwitchPumpOnDone, PumpOnTimeout]):
        new_state = replace(state.re_initialize_maintaining_temperature_and_pump_state(),
                            set_pump_on_timeout_key=None)
        effects = []
        if state.set_pump_on_timeout_key is not None:
            effects = [CancelScheduledEvents(
                key=state.set_pump_on_timeout_key.serialize()
            )]

        effects += [
            PumpingDone()
        ]
        return new_state, effects

    def __guard_free_state(self,
                           state: LEDReadingSagaState,
                           effect: Effect):
        if state.current_stage != LEDReadingSagaStages.FREE:
            raise RuntimeError(f"Stage Action combination not valid: {state.current_stage}-> {effect}")

    @staticmethod
    def __is_pump_on(state: LEDReadingSagaState) -> bool:
        return state.current_stage == LEDReadingSagaStages.SIPPING or \
            state.current_stage == LEDReadingSagaStages.SPITTING or \
            state.set_pump_on_timeout_key is not None

    def __calibrate(self,
                    new_reading: NewReading,
                    state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:

        logger.debug(f"Calibrating with {state.calibration_sequence}")

        if self.__is_calibration_initial_stage(state):
            return self.__register_dark_reading_and_start_calibration(new_reading, state)

        reading = self.__get_a_reading_from_received_new_reading(new_reading, state)
        try:
            check_baseline_reading(reading)
            done, integration_time, led_intensity, calibration_sequence, \
                calibration_mode, iterations = self.calibrator.calibrate(CalibrationAdusTarget.To980.value,
                                                                         reading,
                                                                         state.calibration_sequence,
                                                                         state.calibration_mode,
                                                                         state.calibration_iterations)
        except CouldNotCalibrateError as error:
            return self.__manage_calibration_error(error, reading, state)

        new_state = self.__register_current_reading(state, reading)

        if not done:
            new_state, effects = self.__ask_for_a_new_reading_to_calibrate(led_intensity,
                                                                           integration_time,
                                                                           calibration_sequence,
                                                                           calibration_mode,
                                                                           iterations,
                                                                           new_state)
            return new_state, effects

        # Calibration done:
        #   - State = CALIBRATING_REFERENCE_BASELINE: ReadingMode.BICHROMATIC. Main and reference readings done.
        #                                             RETURN Calibration Done
        #   - State = CALIBRATING_MAIN_BASELINE:
        #                   - ReadingMode.MONOCHROMATIC: main reading done. RETURN Calibration Done
        #                   - ReadingMode.BICHROMATIC:
        #                       - main reading done
        #                       - launch reference reading calibration
        if new_state.current_stage == LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE:
            return self.__calibrate_bichromatic_reading_done(new_state)

        if new_state.mode == ReadingMode.MONOCHROMATIC:
            return self.__calibrate_monochromatic_reading_done(new_state,
                                                               led_intensity,
                                                               integration_time,
                                                               reading)

        return self.__start_reference_bichromatic_reading_calibration(new_state)

    def __perform_a_base_line_reading(self, light_reading_parameters: LedReadingParameters) -> None:
        self.client.light_reading(light_reading_parameters.led_number,
                                  light_reading_parameters.intensity,
                                  light_reading_parameters.integration_time,
                                  ReadingType.BASELINE_CALIBRATION)

    def __perform_a_dark_reading(self, integration_time: Microsecond) -> None:
        self.client.new_reading(integration_time=integration_time)

    def __is_calibration_initial_stage(self, state: LEDReadingSagaState) -> bool:
        return state.calibration_sequence == {}

    def __get_calibrate_base_line_state_reading_parameters(self, state: LEDReadingSagaState) -> LedReadingParameters:
        if state.current_stage == LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE:
            return state.reference_reading_parameters
        return state.main_reading_parameters

    def __register_dark_reading_and_start_calibration(
            self,
            dark_reading: NewReading,
            state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:
        effects = []
        reading_parameters = self.__get_calibrate_base_line_state_reading_parameters(state)
        # we assume that the dark reading is done with zero integration time
        new_state = replace(state,
                            calibration_sequence={0: dark_reading.photodiode_1},
                            calibration_readings=[])
        self.__perform_a_base_line_reading(reading_parameters)
        return new_state, effects

    def __get_a_reading_from_received_new_reading(self,
                                                  new_reading: NewReading,
                                                  state: LEDReadingSagaState) -> MonoChromaticLightReading:
        reading_parameters = self.__get_calibrate_base_line_state_reading_parameters(state)
        return MonoChromaticLightReading(photodiode_1=new_reading.photodiode_1,
                                         photodiode_2=new_reading.photodiode_2,
                                         parameters=reading_parameters,
                                         occurred_at=self.clock.now())

    def __get_calibrate_base_line_next_reading_parameters(self,
                                                          intensity: int,
                                                          integration_time: int,
                                                          state: LEDReadingSagaState) -> LedReadingParameters:
        led_number = state.main_reading_parameters.led_number
        if state.current_stage == LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE:
            led_number = state.reference_reading_parameters.led_number
        parameters = LedReadingParameters(led_number=led_number,
                                          intensity=intensity,
                                          integration_time=integration_time)
        return parameters

    def __register_current_reading(self,
                                   state: LEDReadingSagaState,
                                   reading: MonoChromaticLightReading) -> LEDReadingSagaState:
        return replace(state, calibration_readings=state.calibration_readings + [reading])

    def __ask_for_a_new_reading_to_calibrate(self,
                                             intensity: int,
                                             integration_time: int,
                                             calibration_sequence: Dict,
                                             calibration_mode: CalibrationMode,
                                             iterations: int,
                                             state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:
        effects = []
        next_reading_parameters = self.__get_calibrate_base_line_next_reading_parameters(intensity,
                                                                                         integration_time,
                                                                                         state)
        self.__perform_a_base_line_reading(next_reading_parameters)
        if state.current_stage == LEDReadingSagaStages.CALIBRATING_MAIN_BASELINE:
            new_state = replace(state,
                                main_reading_parameters=replace(state.main_reading_parameters,
                                                                integration_time=integration_time,
                                                                intensity=intensity),
                                calibration_sequence=calibration_sequence,
                                calibration_mode=calibration_mode,
                                calibration_iterations=iterations)
        elif state.current_stage == LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE:
            new_state = replace(state,
                                reference_reading_parameters=replace(state.reference_reading_parameters,
                                                                     integration_time=integration_time,
                                                                     intensity=intensity),
                                calibration_sequence=calibration_sequence,
                                calibration_mode=calibration_mode,
                                calibration_iterations=iterations)
        return new_state, effects

    def __manage_calibration_error(self,
                                   error: CouldNotCalibrateError,
                                   reading: MonoChromaticLightReading,
                                   state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:
        error_message = error.message if hasattr(error, 'message') else error.args[1]
        effects = [CouldNotCalibrateBaseline(led_number=error.led_number,
                                             reading_id=state.reading_id,
                                             integration_time=error.integration_time,
                                             led_intensity=error.led_intensity,
                                             main_photodiode_last_value=reading.photodiode_1,
                                             reference_photodiode_last_value=reading.photodiode_2,
                                             possible_diagnose=error_message)]
        return state.re_initialize_maintaining_temperature_and_pump_state(), effects

    def __calibrate_bichromatic_reading_done(self,
                                             state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:
        effects = [
            BiChromaticBaselineCalibrated(
                parameters=BiChromaticReadingParameters(main=state.main_reading_parameters,
                                                        reference=state.reference_reading_parameters))
        ]
        return state.re_initialize_maintaining_temperature_and_pump_state(), effects

    def __calibrate_monochromatic_reading_done(
            self,
            state: LEDReadingSagaState,
            intensity: int,
            integration_time: int,
            last_reading: MonoChromaticLightReading) -> Tuple[LEDReadingSagaState, List[Effect]]:
        if state.calibration_readings == []:
            photodiode_1_value = last_reading.photodiode_1
            photodiode_2_value = last_reading.photodiode_2
        else:
            photodiode_1_value = state.calibration_readings[-1].photodiode_1
            photodiode_2_value = state.calibration_readings[-1].photodiode_2
        for reading in state.calibration_readings:
            if reading.parameters.intensity == intensity and \
                    reading.parameters.integration_time == integration_time:
                photodiode_1_value = reading.photodiode_1
                photodiode_2_value = reading.photodiode_2
        parameters = state.main_reading_parameters
        parameters.intensity = int(intensity)
        parameters.integration_time = int(integration_time)

        effects = [BaselineCalibrated(parameters=parameters,
                                      main_photodiode_last_value=photodiode_1_value,
                                      reference_photodiode_last_value=photodiode_2_value
                                      )]
        return state.re_initialize_maintaining_temperature_and_pump_state(), effects

    def __start_reference_bichromatic_reading_calibration(
            self,
            state: LEDReadingSagaState) -> Tuple[LEDReadingSagaState, List[Effect]]:
        effects = []
        self.__perform_a_dark_reading(self.CALIBRATION_DARK_READING_INTEGRATION_TIME_IN_MICROSECONDS)
        new_state = replace(state,
                            current_stage=LEDReadingSagaStages.CALIBRATING_REFERENCE_BASELINE,
                            calibration_sequence={},
                            calibration_mode=CalibrationMode.COARSE,
                            calibration_iterations=0)
        return new_state, effects
