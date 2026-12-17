import abc

from domain.device.read.device.led_reading_saga import LEDReadingSagaState


class LEDReadingSagaRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, state: LEDReadingSagaState) -> None:
        pass

    @abc.abstractmethod
    def state(self) -> LEDReadingSagaState:
        pass
