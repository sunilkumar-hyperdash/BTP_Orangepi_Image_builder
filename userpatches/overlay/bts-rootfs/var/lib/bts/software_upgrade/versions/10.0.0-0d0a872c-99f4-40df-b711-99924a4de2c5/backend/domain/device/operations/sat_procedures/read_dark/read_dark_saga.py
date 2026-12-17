import statistics
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Optional, List, Tuple

from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from domain.constants.read_dark import READ_DARK_INTEGRATION_TIME_AND_NUMBER_OF_READINGS_PARAMETERS, \
    READ_DARK_STANDARD_DEVIATION_MAXIMUM_LIMIT_COUNTS, READ_DARK_INTERCEPT_MINIMUM_LIMIT_COUNTS, \
    READ_DARK_INTERCEPT_MAXIMUM_LIMIT_COUNTS, \
    READ_DARK_SLOPE_MINIMUM_LIMIT_PICO_AMPS, READ_DARK_SLOPE_MAXIMUM_LIMIT_PICO_AMPS, \
    READ_DARK_SLOPE_TO_PICO_AMPS_CONSTANT
from domain.device.operations.sat_procedures.read_dark.commands.cancel_read_dark import CancelReadDark
from domain.device.operations.sat_procedures.read_dark.commands.read_dark import ReadDark
from domain.device.operations.sat_procedures.read_dark.events.dark_read_done import DarkReadDone, DarkReadingResult, \
    DarkReadingLinearResult
from domain.device.operations.sat_procedures.read_dark.events.read_dark_cancelled import ReadDarkCancelled
from domain.device.operations.sat_procedures.read_dark.events.read_dark_started import ReadDarkStarted
from domain.device.read.device.new_dark_reading_available import NewDarkReadingAvailable
from domain.device.read.device.perform_dark_reading_command import PerformDarkReading
from domain.math.functions import slope_intercept
from domain.reading.dark_reading import DarkReading
from domain.reading.reading_id import ReadingId


class Stages(Enum):
    FREE = "FREE"
    READING = "READING"


@dataclass
class ReadDarkState:
    stage: Stages = field(default=Stages.FREE)
    reading_id: Optional[ReadingId] = None
    current_integration_time: Optional[int] = None
    pending_integration_time_to_read: List = None
    pending_readings_of_current_integration_time: int = 0
    current_integration_time_readings_done: List[DarkReading] = None
    readings_done: List[DarkReading] = None
    readings_results: List[DarkReadingResult] = field(default_factory=list)


logger = get_logger(__name__)


class ReadDarkSaga:

    @polymorphic
    def handle(self, state: ReadDarkState, effect: ReadDark) -> Tuple[ReadDarkState, List[Effect]]:
        if state.stage != Stages.FREE:
            logger.warning("Restarting an already started dark reading")

        current_integration_time, *rest = list(READ_DARK_INTEGRATION_TIME_AND_NUMBER_OF_READINGS_PARAMETERS)
        readings_to_perform = READ_DARK_INTEGRATION_TIME_AND_NUMBER_OF_READINGS_PARAMETERS[
            current_integration_time]
        next_state = ReadDarkState(stage=Stages.READING,
                                   reading_id=effect.reading_id,
                                   current_integration_time=current_integration_time,
                                   pending_integration_time_to_read=rest,
                                   pending_readings_of_current_integration_time=readings_to_perform,
                                   current_integration_time_readings_done=[],
                                   readings_done=[],
                                   readings_results=[])
        return next_state, \
               [PerformDarkReading(integration_time=current_integration_time,
                                   reading_id=effect.reading_id),
                ReadDarkStarted(effect.reading_id)]

    @polymorphic
    def handle(self, state: ReadDarkState, effect: NewDarkReadingAvailable) -> Tuple[ReadDarkState, List[Effect]]:
        if state.stage != Stages.READING or not self.__is_same_reading_id(state, effect):
            return state, []

        next_state = replace(
            state,
            pending_readings_of_current_integration_time=state.pending_readings_of_current_integration_time - 1,
            current_integration_time_readings_done=[*state.current_integration_time_readings_done, effect.reading],
            readings_done=[*state.readings_done, effect.reading])

        if not self.__current_integration_time_all_reads_done(state=next_state):
            return next_state, [
                PerformDarkReading(integration_time=state.current_integration_time,
                                   reading_id=effect.reading_id)]

        reading_results = self.__get_readings_result(integration_time=next_state.current_integration_time,
                                                     readings=next_state.current_integration_time_readings_done)
        next_state = replace(
            next_state,
            readings_results=[*state.readings_results, reading_results])

        if self.__all_reads_done(state=next_state):
            return self.__return_all_readings_done(state=next_state)

        new_current_integration_time, *rest = list(next_state.pending_integration_time_to_read)
        readings_to_perform = READ_DARK_INTEGRATION_TIME_AND_NUMBER_OF_READINGS_PARAMETERS[
            new_current_integration_time]
        effects = [
            PerformDarkReading(integration_time=new_current_integration_time,
                               reading_id=effect.reading_id)]
        next_state = replace(
            next_state,
            current_integration_time=new_current_integration_time,
            pending_integration_time_to_read=rest,
            pending_readings_of_current_integration_time=readings_to_perform,
            current_integration_time_readings_done=[]
        )

        return next_state, effects

    @polymorphic
    def handle(self, state: ReadDarkState, _: CancelReadDark):
        return ReadDarkState(), [ReadDarkCancelled(state.reading_id)]

    @staticmethod
    def __is_same_reading_id(state: ReadDarkState, effect: NewDarkReadingAvailable) -> bool:
        return effect.reading_id == state.reading_id

    @staticmethod
    def __current_integration_time_all_reads_done(state: ReadDarkState) -> bool:
        return state.pending_readings_of_current_integration_time < 1

    @staticmethod
    def __all_reads_done(state: ReadDarkState) -> bool:
        return not state.pending_integration_time_to_read

    @staticmethod
    def __get_mean_of_photodiode_1_readings(readings: List[DarkReading]) -> float:
        if not readings:
            return 0.0
        photodiode_1_readings = [reading.photodiode_1 for reading in readings]
        return round(statistics.mean(photodiode_1_readings), 0)

    @staticmethod
    def __get_mean_of_photodiode_2_readings(readings: List[DarkReading]) -> float:
        if not readings:
            return 0.0
        photodiode_2_readings = [reading.photodiode_2 for reading in readings]
        return round(statistics.mean(photodiode_2_readings), 0)

    @staticmethod
    def __get_stddev_of_photodiode_1_readings(readings: List[DarkReading]) -> float:
        if not readings:
            return 0.0
        if len(readings) == 1:
            return 0.0
        photodiode_1_readings = [reading.photodiode_1 for reading in readings]
        return round(statistics.stdev(photodiode_1_readings), 0)

    @staticmethod
    def __get_stddev_of_photodiode_2_readings(readings: List[DarkReading]) -> float:
        if not readings:
            return 0.0
        if len(readings) == 1:
            return 0.0
        photodiode_2_readings = [reading.photodiode_2 for reading in readings]
        return round(statistics.stdev(photodiode_2_readings), 0)

    def __get_readings_result(self, integration_time: int, readings: List[DarkReading]) -> DarkReadingResult:
        mean_photodiode_1 = self.__get_mean_of_photodiode_1_readings(readings)
        mean_photodiode_2 = self.__get_mean_of_photodiode_2_readings(readings)
        stddev_photodiode_1 = self.__get_stddev_of_photodiode_1_readings(readings)
        stddev_photodiode_2 = self.__get_stddev_of_photodiode_2_readings(readings)
        readings_to_perform = READ_DARK_INTEGRATION_TIME_AND_NUMBER_OF_READINGS_PARAMETERS[integration_time]
        return DarkReadingResult(
            integration_time=int(integration_time),
            number_of_readings=readings_to_perform,
            main_photodiode_mean=mean_photodiode_1,
            reference_photodiode_mean=mean_photodiode_2,
            main_photodiode_std_dev=stddev_photodiode_1,
            reference_photodiode_std_dev=stddev_photodiode_2
        )

    @staticmethod
    def __get_readings_linear_result(state: ReadDarkState) -> DarkReadingLinearResult:
        photodiode_1_points = [[reading.integration_time, reading.main_photodiode_mean]
                               for reading in state.readings_results]
        photodiode_2_points = [[reading.integration_time, reading.reference_photodiode_mean]
                               for reading in state.readings_results]
        try:
            photodiode_1_slope, photodiode_1_intercept = slope_intercept(photodiode_1_points)
            photodiode_1_slope = round((photodiode_1_slope * READ_DARK_SLOPE_TO_PICO_AMPS_CONSTANT), 3)
            photodiode_1_intercept = round(photodiode_1_intercept, 0)
        except Exception as e:
            logger.error(f"Error calculating slope and intercept for photodiode 1: {e}")
            photodiode_1_slope, photodiode_1_intercept = 0.0, 0.0
        try:
            photodiode_2_slope, photodiode_2_intercept = slope_intercept(photodiode_2_points)
            photodiode_2_slope = round((photodiode_2_slope * READ_DARK_SLOPE_TO_PICO_AMPS_CONSTANT), 3)
            photodiode_2_intercept = round(photodiode_2_intercept, 0)
        except Exception as e:
            logger.error(f"Error calculating slope and intercept for photodiode 2: {e}")
            photodiode_2_slope, photodiode_2_intercept = 0.0, 0.0

        return DarkReadingLinearResult(
            main_photodiode_slope=photodiode_1_slope,
            main_photodiode_intercept=photodiode_1_intercept,
            reference_photodiode_slope=photodiode_2_slope,
            reference_photodiode_intercept=photodiode_2_intercept
        )

    def __return_all_readings_done(self,
                                   state: ReadDarkState) -> Tuple[ReadDarkState, List[Effect]]:
        readings_linear_result = self.__get_readings_linear_result(state=state)
        effects = [
            DarkReadDone(
                readings=state.readings_done,
                readings_results=state.readings_results,
                readings_linear_result=readings_linear_result,
                std_dev_maximum_limit=READ_DARK_STANDARD_DEVIATION_MAXIMUM_LIMIT_COUNTS,
                intercept_minimum_limit=READ_DARK_INTERCEPT_MINIMUM_LIMIT_COUNTS,
                intercept_maximum_limit=READ_DARK_INTERCEPT_MAXIMUM_LIMIT_COUNTS,
                slope_minimum_limit=READ_DARK_SLOPE_MINIMUM_LIMIT_PICO_AMPS,
                slope_maximum_limit=READ_DARK_SLOPE_MAXIMUM_LIMIT_PICO_AMPS)
        ]
        next_state = ReadDarkState()
        return next_state, effects
