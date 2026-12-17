import abc

from domain.device.operations.device_test.all_in_device_test_saga import AllInDeviceTestSagaState


class AllInDeviceTestSagaStateRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: AllInDeviceTestSagaState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> AllInDeviceTestSagaState:
        pass
