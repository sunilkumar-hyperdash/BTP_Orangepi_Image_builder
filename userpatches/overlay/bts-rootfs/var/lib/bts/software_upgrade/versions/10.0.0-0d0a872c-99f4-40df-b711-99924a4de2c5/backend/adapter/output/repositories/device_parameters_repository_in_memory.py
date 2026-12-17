from domain.device.parameters.device_parameters import DeviceParameters
from domain.device.parameters.parameters_repository import DeviceParametersRepository


class DeviceParametersRepositoryInMemory(DeviceParametersRepository):
    def __init__(self, initial_device_parameters: DeviceParameters = None):
        if initial_device_parameters is not None:
            self.parameters = initial_device_parameters
        else:
            self.parameters = DeviceParameters()

    def save(self, state: DeviceParameters) -> None:
        self.parameters = state

    def get(self) -> DeviceParameters:
        return self.parameters
