import abc

from domain.device.operations.sat_procedures.thermal_system_calibration.thermal_system_calibration_process import ThermalSystemCalibrationState


class ThermalSystemCalibrationProcessRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: ThermalSystemCalibrationState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> ThermalSystemCalibrationState:
        pass
