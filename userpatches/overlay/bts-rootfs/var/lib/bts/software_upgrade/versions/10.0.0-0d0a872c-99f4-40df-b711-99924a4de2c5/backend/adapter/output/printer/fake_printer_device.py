from adapter.output.logging.logger import get_logger
from domain.printing.printer_device import PrinterDevice

logger = get_logger(__name__)


class FakePrinterDevice(PrinterDevice):
    output = ''

    def text(self, text: str):
        self.output += text
        logger.debug(f'printing: {text}')

    def ln(self, number: int = 1):
        pass

    def align_center(self):
        pass

    def align_left(self):
        pass

    def align_right(self):
        pass

    def normal(self):
        pass

    def bold(self, enable: bool = True):
        pass

    def double(self, enable: bool = True):
        pass

    def underline(self, enable: bool = True):
        pass

    def title(self, enable: bool = True):
        pass
