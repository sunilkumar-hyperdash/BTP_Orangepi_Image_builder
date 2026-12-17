import dataclasses
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional

from injector import inject
from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from domain.device.cuvette_type import CuvetteType
from domain.device.operations.sat_procedures.wavelength_calibration_values.all_wavelengths_calibrated import \
    AllWavelengthsCalibrated, CalibrationResult, CalibrationResultFailed, CalibrationResultSuccess
from domain.device.operations.sat_procedures.wavelength_calibration_values.calibrate_all_wavelengths import \
    CalibrateAllWavelengths
from domain.device.operations.sat_procedures.wavelength_calibration_values.calibrate_all_wavelengths_cancelled import \
    CalibrateAllWavelengthsCancelled
from domain.device.operations.sat_procedures.wavelength_calibration_values.cancel_calibrate_all_wavelengths import \
    CancelCalibrateAllWavelengths
from domain.device.operations.sat_procedures.wavelength_calibration_values.wavelength_calibration_values_started \
    import WavelengthCalibrationValuesStarted
from domain.device.parameters.device_parameters import LedParameters
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.technique.absorbance.events.absorbance_measure_cancelled import AbsorbanceMeasureCancelled
from domain.device.read.technique.baseline.baseline_calibrated import BaselineCalibrated
from domain.device.read.technique.baseline.calibrate_baseline import CalibrateBaseline
from domain.device.read.technique.baseline.could_not_calibrate_baseline import CouldNotCalibrateBaseline
from domain.device.read.technique.concentration.technique.kinetic.start_sampling import StartSampling
from domain.device.read.technique.sum_placing.place_sum import PlaceSum
from domain.device.read.technique.sum_placing.sum_ready_to_measure import SUMReadyToMeasure
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId

logger = get_logger(__name__)


class WavelengthCalibrationValuesStages(Enum):
    FREE = 'FREE'
    PLACING = 'PLACING'
    CALIBRATING_LIGHT = 'CALIBRATING_LIGHT'


@dataclass
class WavelengthCalibrationValuesState:
    reading_id: Optional[ReadingId] = field(default=None)
    stage: WavelengthCalibrationValuesStages = field(default=WavelengthCalibrationValuesStages.FREE)
    lights_to_calibrate: List[LedParameters] = field(default_factory=lambda: [])
    lights_calibrated: List[CalibrationResult] = field(default_factory=lambda: [])


class WavelengthCalibrationValuesProcess:
    @inject
    def __init__(self, device_parameters: DeviceParametersProvider):
        self.device_parameters = device_parameters
        self.lights_to_calibrate = None

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, effect: CalibrateAllWavelengths):
        if state.stage != WavelengthCalibrationValuesStages.FREE:
            logger.warning('Restarting an already started wavelength calibration')
        return WavelengthCalibrationValuesState(stage=WavelengthCalibrationValuesStages.PLACING,
                                                reading_id=effect.reading_id,
                                                lights_to_calibrate=self.device_parameters.provide().led_setup), \
            [PlaceSum(reading_id=effect.reading_id,
                      sample_volume=300,
                      temperature=Temperature(37),
                      stabilization_time=5,
                      incubation_time=0,
                      cuvette_type=CuvetteType.FLOW_CELL,
                      carryover_movement=False,
                      forward_steps_correction=0,
                      backward_steps_correction=0), WavelengthCalibrationValuesStarted()]

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, _: SUMReadyToMeasure):
        if state.stage == WavelengthCalibrationValuesStages.PLACING:
            current = state.lights_to_calibrate[0].parameters
            return dataclasses.replace(state, stage=WavelengthCalibrationValuesStages.CALIBRATING_LIGHT,
                                       lights_to_calibrate=state.lights_to_calibrate[1:]), [
                StartSampling(reading_id=state.reading_id),
                CalibrateBaseline(reading_id=state.reading_id,
                                  parameters=LedReadingParameters(current.led_number, current.intensity,
                                                                  current.integration_time))]
        else:
            return state, [StartSampling(reading_id=state.reading_id)]

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, __: CancelCalibrateAllWavelengths):
        return WavelengthCalibrationValuesState(), [CalibrateAllWavelengthsCancelled(state.reading_id)]

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, _: AbsorbanceMeasureCancelled):
        if state.stage == WavelengthCalibrationValuesStages.PLACING:
            return WavelengthCalibrationValuesState(), []
        else:
            return state, []

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, event: BaselineCalibrated):
        if state.stage == WavelengthCalibrationValuesStages.CALIBRATING_LIGHT:
            current_wavelength = list(filter(
                lambda wavelength_info: wavelength_info.parameters.led_number == event.parameters.led_number,
                self.device_parameters.provide().led_setup))[0].wavelength
            lights_calibrated = [*state.lights_calibrated,
                                 CalibrationResultSuccess(
                                     **dataclasses.asdict(event.parameters),
                                     wavelength=current_wavelength,
                                     main_photodiode_last_value=event.main_photodiode_last_value,
                                     reference_photodiode_last_value=event.reference_photodiode_last_value)]
            if len(state.lights_to_calibrate) != 0:
                next = state.lights_to_calibrate[0].parameters
                return dataclasses.replace(state, stage=WavelengthCalibrationValuesStages.CALIBRATING_LIGHT,
                                           lights_to_calibrate=state.lights_to_calibrate[1:],
                                           lights_calibrated=lights_calibrated), [
                    CalibrateBaseline(reading_id=state.reading_id,
                                      parameters=LedReadingParameters(next.led_number, next.intensity,
                                                                      next.integration_time))]
            else:
                return WavelengthCalibrationValuesState(stage=WavelengthCalibrationValuesStages.FREE,
                                                        lights_to_calibrate=[],
                                                        lights_calibrated=[]), [
                    AllWavelengthsCalibrated(lights_calibrated)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: WavelengthCalibrationValuesState, event: CouldNotCalibrateBaseline):
        if self.__is_not_my_reading(state.reading_id, event.reading_id):
            return state, []
        if state.stage == WavelengthCalibrationValuesStages.CALIBRATING_LIGHT:
            current_wavelength = list(filter(
                lambda wavelength_info: wavelength_info.parameters.led_number == event.led_number,
                self.device_parameters.provide().led_setup))[0].wavelength
            lights_calibrated = [*state.lights_calibrated,
                                 CalibrationResultFailed(
                                     led_number=event.led_number,
                                     wavelength=current_wavelength,
                                     error=f"(integration time: {event.integration_time}, "
                                           f"led intensity: {event.led_intensity}, "
                                           f"main ADU: {event.main_photodiode_last_value}, "
                                           f"reference ADU: {event.reference_photodiode_last_value}), "
                                           f"possible diagnose: {event.possible_diagnose})")]
            if state.lights_to_calibrate:
                next = state.lights_to_calibrate[0].parameters
                return dataclasses.replace(state, stage=WavelengthCalibrationValuesStages.CALIBRATING_LIGHT,
                                           lights_to_calibrate=state.lights_to_calibrate[1:],
                                           lights_calibrated=lights_calibrated), [
                    CalibrateBaseline(reading_id=state.reading_id,
                                      parameters=LedReadingParameters(next.led_number, next.intensity,
                                                                      next.integration_time))]
            else:
                return WavelengthCalibrationValuesState(stage=WavelengthCalibrationValuesStages.FREE,
                                                        lights_to_calibrate=[],
                                                        lights_calibrated=[]), [
                    AllWavelengthsCalibrated(lights_calibrated)]
        else:
            return state, []

    def __is_not_my_reading(self, my_reading_id, incoming_reading_id):
        return my_reading_id != incoming_reading_id
