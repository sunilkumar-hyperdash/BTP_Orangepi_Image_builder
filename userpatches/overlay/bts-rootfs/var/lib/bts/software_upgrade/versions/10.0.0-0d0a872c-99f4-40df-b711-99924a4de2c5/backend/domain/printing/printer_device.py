import abc


class PrinterDevice(abc.ABC):

    @abc.abstractmethod
    def text(self, text: str):
        pass

    @abc.abstractmethod
    def ln(self, number: int = 1):
        pass

    @abc.abstractmethod
    def align_center(self):
        pass

    @abc.abstractmethod
    def align_left(self):
        pass

    @abc.abstractmethod
    def align_right(self):
        pass

    @abc.abstractmethod
    def normal(self):
        pass

    @abc.abstractmethod
    def bold(self, enable: bool = True):
        pass

    @abc.abstractmethod
    def double(self, enable: bool = True):
        pass

    @abc.abstractmethod
    def underline(self, enable: bool = True):
        pass

    @abc.abstractmethod
    def title(self, enable: bool = True):
        pass
