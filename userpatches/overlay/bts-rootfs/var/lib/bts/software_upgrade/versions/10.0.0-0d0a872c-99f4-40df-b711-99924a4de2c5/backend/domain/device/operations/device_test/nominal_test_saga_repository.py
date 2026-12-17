import abc

from domain.device.operations.device_test.nominal_device_test_saga import NominalDeviceTestSagaState


class NominalDeviceTestSagaStateRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: NominalDeviceTestSagaState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> NominalDeviceTestSagaState:
        pass
