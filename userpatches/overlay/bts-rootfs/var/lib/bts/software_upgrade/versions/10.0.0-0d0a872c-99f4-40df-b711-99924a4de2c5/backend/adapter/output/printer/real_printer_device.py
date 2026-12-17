from escpos.printer import Serial

from adapter.output.logging.logger import get_logger
from domain.printing.printer_device import PrinterDevice

logger = get_logger(__name__)


class RealPrinterDevice(PrinterDevice):
    LEFT_ALIGN = 'left'
    CENTER_ALIGN = 'center'
    RIGHT_ALIGN = 'right'

    _align = LEFT_ALIGN
    _changed = True
    _bold = False
    _underline = False
    _double_height = False
    _double_width = False

    def __init__(self, serial_device_path: str):
        self.printer = Serial(
            devfile=serial_device_path, baudrate=19200, dsrdtr=False, xonxoff=True
        )
        self.printer.open()

    def text(self, text: str):
        if self._changed:
            self.printer.set(
                bold=self._bold, underline=self._underline, align=self._align,
                double_width=self._double_width, double_height=self._double_height
            )
            self._changed = False
        self.printer.text(text)

    def ln(self, lines: int = 1):
        self.printer.ln(lines)

    def align_center(self):
        self._align = self.CENTER_ALIGN
        self._changed = True

    def align_left(self):
        self._align = self.LEFT_ALIGN
        self._changed = True

    def align_right(self):
        self._align = self.RIGHT_ALIGN
        self._changed = True

    def normal(self):
        self._align = self.LEFT_ALIGN
        self._bold = False
        self._double_height = False
        self._double_width = False
        self._underline = False
        self._changed = True

    def bold(self, enable: bool = True):
        self._bold = enable
        self._changed = True

    def double(self, enable: bool = True):
        self._double_height = enable
        self._double_width = enable
        self._changed = True

    def underline(self, enable: bool = True):
        self._underline = enable
        self._changed = True

    def title(self, enable: bool = True):
        self._align = self.CENTER_ALIGN
        self._bold = enable
        self._underline = enable
        self._double_width = enable
        self._changed = True
