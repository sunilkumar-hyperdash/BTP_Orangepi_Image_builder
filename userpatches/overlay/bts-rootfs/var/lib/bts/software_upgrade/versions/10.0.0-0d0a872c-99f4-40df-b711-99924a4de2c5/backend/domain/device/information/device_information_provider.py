import abc

from domain.device.information.device_information import DeviceInformation


class DeviceInformationProvider(abc.ABC):
    @abc.abstractmethod
    def provide(self) -> DeviceInformation:
        pass
