from dataclasses import replace
from typing import Tuple, List

from injector import inject
from polypie import polymorphic

from common.cqrs.effects import Effect
from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_function_calculated import \
    ThermalSystemCalibrationFunctionCalculated
from domain.device.parameters.StepsUntilCuvetteUpdated import StepsUntilCuvetteUpdated
from domain.device.parameters.parameters_repository import DeviceParametersRepository
from domain.device.parameters.update_steps_until_cuvette import UpdateStepsUntilCuvette


class DeviceParametersUpdater:
    @inject
    def __init__(self, repository: DeviceParametersRepository):
        self.repository = repository

    @polymorphic
    def execute(self, command: UpdateStepsUntilCuvette) -> Tuple[None, List[Effect]]:
        parameters = self.repository.get()
        self.repository.save(replace(parameters, steps_until_cuvette=command.steps_until_cuvette))
        return None, [StepsUntilCuvetteUpdated(steps_until_cuvette=command.steps_until_cuvette,
                                               operation_id=command.operation_id)]

    @polymorphic
    def handle(self, event: ThermalSystemCalibrationFunctionCalculated) -> Tuple[None, List[Effect]]:
        parameters = self.repository.get()
        self.repository.save(replace(
            parameters,
            thermal_system_calibration_straight_scaling_factor=event.straight_line.scaling_factor,
            thermal_system_calibration_straight_shift=event.straight_line.shift
        ))
        return None, []
