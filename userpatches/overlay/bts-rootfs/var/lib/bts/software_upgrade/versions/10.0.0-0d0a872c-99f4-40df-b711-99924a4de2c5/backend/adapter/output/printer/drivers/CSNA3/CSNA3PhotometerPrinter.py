from polypie import polymorphic

from domain.device.read.technique.absorbance.entities.absorbance_measure import AbsorbanceMeasure


class CSNA4PhotometerPrinter:
    def __init__(self, header: str = ''):
        self.header = header
        self.ESC = '\x1b'

    @polymorphic
    def print(self, absorbance_measure: AbsorbanceMeasure) -> str:
        output = self.header
        output += self.center()
        output += self.start_title()
        output += "ABSORBANCE\n"
        output += self.end_title()
        output += f"\n"
        output += self.start_emphasis()
        output += f"    {absorbance_measure.result.value} ABS\n"
        output += self.end_emphasis()
        output += self.left_justify()
        output += f"\n"
        output += f"PARAMATERS:\n"
        output += f"main wavelength: {absorbance_measure.parameters.main_wavelength}\n"
        output += f"reference wavelength: {absorbance_measure.parameters.reference_wavelength}\n" if absorbance_measure.parameters.reference_wavelength is not None else ""
        output += f"temperature: {absorbance_measure.parameters.temperature.value}\n"
        output += f"stabilization time: {absorbance_measure.parameters.stabilization_time}\n"
        output += self.feed()
        return output

    def left_justify(self) -> str:
        return self.ESC + '\x610'

    def center(self) -> str:
        return self.ESC + '\x611'

    def right_justify(self) -> str:
        return self.ESC + '\x612'

    def feed(self, lines=1) -> str:
        return self.ESC + '\x10' * lines

    def start_title(self) -> str:
        return self.ESC + '\x0E'

    def end_title(self) -> str:
        return self.ESC + '\x14'

    def start_emphasis(self) -> str:
        return self.ESC + '\x45'

    def end_emphasis(self) -> str:
        return self.ESC + '\x45'
