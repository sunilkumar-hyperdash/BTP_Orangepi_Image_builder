import abc

from domain.device.operations.sat_procedures.wavelength_calibration_values.wavelength_calibration_values_process import \
    WavelengthCalibrationValuesState


class WavelengthCalibrationValuesProcessStateRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: WavelengthCalibrationValuesState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> WavelengthCalibrationValuesState:
        pass
