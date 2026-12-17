from domain.device.read.technique.absorbance.diagnose_light_reading_problem import LightReadingProblem
from domain.unit_types import Microsecond


class AbsorbanceCalculationError(RuntimeError):
    def __init__(self,
                 integration_time: Microsecond,
                 led_intensity: int,
                 led_number: int,
                 possible_diagnose: str,
                 main_photodiode_value: int,
                 reference_photodiode_value: int):
        self.integration_time = integration_time
        self.led_intensity = led_intensity
        self.led_number = led_number
        self.possible_diagnose = possible_diagnose
        self.main_photodiode_value = main_photodiode_value
        self.reference_photodiode_value = reference_photodiode_value
