import abc

from domain.device.parameters.device_parameters import DeviceParameters


class DeviceParametersRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: DeviceParameters) -> None:
        pass

    @abc.abstractmethod
    def get(self) -> DeviceParameters:
        pass
