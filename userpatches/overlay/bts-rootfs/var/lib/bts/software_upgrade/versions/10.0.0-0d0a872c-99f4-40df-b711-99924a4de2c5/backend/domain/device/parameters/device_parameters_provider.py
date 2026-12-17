from injector import inject

from domain.device.parameters.device_parameters import DeviceParameters
from domain.device.parameters.parameters_repository import DeviceParametersRepository


class DeviceParametersProvider:
    @inject
    def __init__(self, parameters_repository: DeviceParametersRepository):
        self.parameters_repository = parameters_repository

    def provide(self) -> DeviceParameters:
        return self.parameters_repository.get()
