from dataclasses import field, dataclass, replace
from enum import Enum
from typing import Tuple, List, Optional

from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from domain.device.operations.sat_procedures.thermal_system_calibration.calibrate_thermal_system_function import \
    CalibrateThermalSystemFunction
from domain.device.operations.sat_procedures.thermal_system_calibration.cancel_thermal_system_calibration import \
    CancelThermalSystemCalibration
from domain.device.operations.sat_procedures.thermal_system_calibration.set_raw_high_thermal_system_calibration_value \
    import SetRawHighThermalSystemCalibrationValue
from domain.device.operations.sat_procedures.thermal_system_calibration.set_raw_low_thermal_system_calibration_value \
    import SetRawLowThermalSystemCalibrationValue
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_cancelled import \
    ThermalSystemCalibrationCanceled
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_function_calculated \
    import ThermalSystemCalibrationFunctionCalculated
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_raw_low_set import \
    ThermalSystemCalibrationRawLowSet
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_reference_high_temperature_reached import \
    ThermalSystemCalibrationReferenceHighTemperatureReached
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_reference_low_temperature_reached import \
    ThermalSystemCalibrationReferenceLowTemperatureReached
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.device.temperature.commands.set_sample_temperature import SetSampleTemperature
from domain.device.temperature.events.temperature_stabilized import TemperatureStabilized
from domain.math.straight_line import StraightLine
from domain.operation_id import OperationId

logger = get_logger(__name__)


class ThermalSystemCalibrationStage(Enum):
    FREE = 'FREE'
    WAITING_TO_REACH_LOWER_TEMPERATURE = 'WAITING_TO_REACH_LOWER_TEMPERATURE'
    WAITING_RAW_LOW_INPUT = 'WAITING_RAW_LOW_INPUT'
    WAITING_TO_REACH_MAX_TEMPERATURE = 'WAITING_TO_REACH_MAX_TEMPERATURE'
    WAITING_RAW_MAX_INPUT = 'WAITING_RAW_MAX_INPUT'


@dataclass
class ThermalSystemCalibrationState:
    stage: ThermalSystemCalibrationStage = field(default=ThermalSystemCalibrationStage.FREE)
    operation_id: Optional[OperationId] = field(default=None)
    raw_low: Optional[Temperature] = field(default=None)
    reference_low: Temperature = field(default=Temperature(25))
    reference_high: Temperature = field(default=Temperature(37))


class ThermalSystemCalibrationProcess:
    @polymorphic
    def handle(self, state: ThermalSystemCalibrationState, effect: CalibrateThermalSystemFunction) -> \
            Tuple[ThermalSystemCalibrationState, List[Effect]]:
        if state.stage != ThermalSystemCalibrationStage.FREE:
            logger.warning('Restarting an already started wavelength calibration')
        return replace(state,
                       stage=ThermalSystemCalibrationStage.WAITING_TO_REACH_LOWER_TEMPERATURE,
                       operation_id=effect.operation_id), \
            [SetSampleTemperature(state.reference_low, ignore_thermal_adjustment=True)]

    @polymorphic
    def handle(self, state: ThermalSystemCalibrationState, effect: TemperatureStabilized) -> \
            Tuple[ThermalSystemCalibrationState, List[Effect]]:
        if state.stage == ThermalSystemCalibrationStage.WAITING_TO_REACH_LOWER_TEMPERATURE:
            return replace(state, stage=ThermalSystemCalibrationStage.WAITING_RAW_LOW_INPUT), \
                [ThermalSystemCalibrationReferenceLowTemperatureReached(state.operation_id, effect.temperature)]
        elif state.stage == ThermalSystemCalibrationStage.WAITING_TO_REACH_MAX_TEMPERATURE:
            return replace(state, stage=ThermalSystemCalibrationStage.WAITING_RAW_MAX_INPUT), \
                [ThermalSystemCalibrationReferenceHighTemperatureReached(state.operation_id, effect.temperature)]
        else:
            return state, []

    @polymorphic
    def handle(self, state: ThermalSystemCalibrationState, effect: SetRawLowThermalSystemCalibrationValue) -> \
            Tuple[ThermalSystemCalibrationState, List[Effect]]:
        if state.stage == ThermalSystemCalibrationStage.WAITING_RAW_LOW_INPUT:
            return replace(state,
                           stage=ThermalSystemCalibrationStage.WAITING_TO_REACH_MAX_TEMPERATURE,
                           raw_low=effect.raw_low), \
                [
                    ThermalSystemCalibrationRawLowSet(state.operation_id, effect.raw_low),
                    SetSampleTemperature(state.reference_high, ignore_thermal_adjustment=True)
                ]
        else:
            return state, []

    @polymorphic
    def handle(self, state: ThermalSystemCalibrationState, effect: SetRawHighThermalSystemCalibrationValue) -> \
            Tuple[ThermalSystemCalibrationState, List[Effect]]:
        if state.stage == ThermalSystemCalibrationStage.WAITING_RAW_MAX_INPUT:
            if effect.raw_high.value <= state.raw_low.value:
                raise ValueError(f'Higher raw temperature ({effect.raw_high.value}) must be bigger than low raw '
                                 f'temperature ({state.raw_low.value})')
            straight_line = StraightLine.from_two_point_reference(state.raw_low.value,
                                                                  effect.raw_high.value,
                                                                  state.reference_low.value,
                                                                  state.reference_high.value)
            #In order to avoid ignoring same temperature twice, we set the temperature to a value lower than the
            #stablisized temperature that is the reference_high one
            return ThermalSystemCalibrationState(), [
                ThermalSystemCalibrationFunctionCalculated(state.operation_id, straight_line),
                SetSampleTemperature(temperature=Temperature(state.reference_high.value-1),
                                     ignore_thermal_adjustment=False,
                                     temperature_stabilization_time=1),
                SetSampleTemperature(state.reference_high,
                                     ignore_thermal_adjustment=False,
                                     temperature_stabilization_time=1)
            ]
        else:
            return state, []

    @polymorphic
    def handle(self, _: ThermalSystemCalibrationState, effect: CancelThermalSystemCalibration) -> \
            Tuple[ThermalSystemCalibrationState, List[Effect]]:
        return ThermalSystemCalibrationState(), [ThermalSystemCalibrationCanceled(effect.operation_id)]
