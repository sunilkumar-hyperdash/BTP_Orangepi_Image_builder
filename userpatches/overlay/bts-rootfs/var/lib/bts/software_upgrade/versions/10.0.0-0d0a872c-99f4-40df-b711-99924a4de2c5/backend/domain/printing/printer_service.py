from typing import List, Tuple, Union

from injector import inject

from apps.api.app.tools import FromUntypedDict
from common.cqrs.effects import Effect
from common.time.clock.domain.clock import Clock
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.technique.absorbance.entities.absorbance_measure import AbsorbanceMeasure
from domain.device.read.technique.absorbance.events.absorbance_measured_event import AbsorbanceMeasured
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import ReadingMode
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.device.settings.settings_repository import DeviceSettingsRepository
from domain.measure.absorbance.absorbance import Absorbance
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured
from domain.printing.format_for_presentation import format_number_for_presentation
from domain.printing.print_absorbance_measure import PrintAbsorbanceMeasure
from domain.printing.print_historical_record import PrintHistoricalRecord
from domain.printing.printer_device import PrinterDevice
from domain.printing.printing_end import PrintingDoneEvent
from domain.reading.bichromatic_parameters import BiChromaticReadingParameters
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.reading_id import ReadingId
from adapter.output.logging.logger import get_logger


logger = get_logger(__name__)


class PrinterService:

    TIME_FORMAT = '%Y-%m-%d %H:%M:%S'

    PARAM_TIME_LITERAL = 'time:'
    PARAM_ABSORBANCE_LITERAL = 'absorbance:'
    PARAM_CONCENTRATION_LITERAL = 'concentration:'
    PARAM_MAIN_WAVELENGTH_LITERAL = 'main wavelength:'
    PARAM_REFERENCE_WAVELENGTH_LITERAL = 'reference wavelength:'
    PARAM_TEMPERATURE_LITERAL = 'temperature:'
    PARAM_SAMPLE_ID_LITERAL = 'Sample Id:'

    HEADER_CALIBRATION = 'CALIBRATION'
    HEADER_QUALITY_CONTROL = 'QUALITY CONTROL'
    HEADER_BLANK = 'BLANK'
    HEADER_ABSORBANCE = 'ABSORBANCE'
    ABSORBANCE_UNITS = 'ABS'

    LINES_BETWEEN_PRINTS = 3
    NUMBER_OF_DECIMAL_PLACES = 3
    MAX_CHARS_IN_A_LINE = 32

    @inject
    def __init__(self, printer_device: PrinterDevice,
                 historical_data_repository: HistoricalDataRepository,
                 technique_definitions: TechniqueDefinitionsRepository,
                 device_settings_repository: DeviceSettingsRepository,
                 device_parameters_provider: DeviceParametersProvider,
                 clock: Clock,
                 from_untyped_dict: FromUntypedDict):
        self.clock = clock
        self.historical_data_repository = historical_data_repository
        self.technique_definitions = technique_definitions
        self.printer_device = printer_device
        self.header = device_settings_repository.get().report_head_line
        self.__device_parameters_provider = device_parameters_provider
        self.from_untyped_dict = from_untyped_dict

    def _print_header(self, header: str):
        if header != '':
            self.printer_device.text(f"{header}\n")
        self.printer_device.normal()

    def _print_finish(self):
        self.printer_device.ln(self.LINES_BETWEEN_PRINTS)
        self.printer_device.normal()

    def _print_measure_parameters(self, parameters_dict: dict, ordering: list):
        ordered_dict = {}
        for key in ordering:
            if key in parameters_dict:
                ordered_dict[key] = parameters_dict[key]

        text = ''
        for parameter_text, parameter_value in ordered_dict.items():
            value_width = self.MAX_CHARS_IN_A_LINE - len(parameter_text)
            if value_width < 0:
                value_width = self.MAX_CHARS_IN_A_LINE
            parameter_value = f"{parameter_value}\n"
            text += f"{parameter_text: <}{parameter_value: >{value_width}}"
        self.printer_device.text(text)

    def _print_measure(self, technique_name, params_dict, params_order, measure_header=None):
        self._print_header(technique_name)
        if measure_header:
            self._print_header(measure_header)
        self._print_measure_parameters(params_dict, params_order)
        self._print_finish()

    def _get_params_dict(self, absorbance, param_value_units_arrays=None):
        common_params = {
            self.PARAM_TIME_LITERAL: self.clock.now().strftime(self.TIME_FORMAT),
            self.PARAM_ABSORBANCE_LITERAL: f"{absorbance} {self.ABSORBANCE_UNITS}",
        }

        if param_value_units_arrays:
            params_dict = {
                param: f"{value} {units}" if units is not None else f"{value}"
                for param, value, units in param_value_units_arrays
            }
            common_params.update(params_dict)

        return common_params

    def _print_absorbance_measure(self, measure: AbsorbanceMeasure):
        absorbance_measure_ordering = [
            self.PARAM_ABSORBANCE_LITERAL, self.PARAM_MAIN_WAVELENGTH_LITERAL, self.PARAM_REFERENCE_WAVELENGTH_LITERAL,
            self.PARAM_TEMPERATURE_LITERAL, self.PARAM_TIME_LITERAL
        ]

        formatted_absorbance_value = format_number_for_presentation(
            measure.result.value, self.NUMBER_OF_DECIMAL_PLACES
        )

        param_value_units_arrays = [
            (self.PARAM_MAIN_WAVELENGTH_LITERAL, measure.parameters.main_wavelength, None),
            (self.PARAM_TEMPERATURE_LITERAL, measure.parameters.temperature.value, None)
        ]
        if measure.parameters.reference_wavelength is not None and measure.parameters.reading_mode == ReadingMode.BICHROMATIC:
            param_value_units_arrays.append(
                (self.PARAM_REFERENCE_WAVELENGTH_LITERAL, measure.parameters.reference_wavelength, None)
            )

        params_dict = self._get_params_dict(formatted_absorbance_value, param_value_units_arrays)
        # At this moment we don't want stabilization time to be printed
        # params_dict["stabilization time:"] = measure.parameters.stabilization_time

        self._print_measure(
            self.header, params_dict, absorbance_measure_ordering, self.HEADER_ABSORBANCE
        )

    def _print_absorbance(self, absorbance: Absorbance,
                         parameters: Union[
                             LedReadingParameters, BiChromaticReadingParameters
                         ]):
        absorbance_ordering = [
            self.PARAM_ABSORBANCE_LITERAL, self.PARAM_MAIN_WAVELENGTH_LITERAL, self.PARAM_REFERENCE_WAVELENGTH_LITERAL,
            self.PARAM_TIME_LITERAL
        ]

        device_parameters = self.__device_parameters_provider.provide()
        if isinstance(parameters, BiChromaticReadingParameters):
            main_wavelength = next(
                led.wavelength for led in device_parameters.led_setup
                if led.parameters.led_number == parameters.main.led_number
            )
            reference_wavelength = next(
                led.wavelength for led in device_parameters.led_setup
                if led.parameters.led_number == parameters.reference.led_number
            )
        else:
            main_wavelength = next(
                led.wavelength for led in device_parameters.led_setup
                if led.parameters.led_number == parameters.led_number
            )
            reference_wavelength = None

        formatted_absorbance_value = format_number_for_presentation(
            absorbance.value, self.NUMBER_OF_DECIMAL_PLACES
        )

        param_value_units_arrays = [
            (self.PARAM_MAIN_WAVELENGTH_LITERAL, main_wavelength, None)
        ]
        if reference_wavelength is not None:
            param_value_units_arrays.append(
                (self.PARAM_REFERENCE_WAVELENGTH_LITERAL, reference_wavelength, None)
            )

        params_dict = self._get_params_dict(formatted_absorbance_value, param_value_units_arrays)

        self._print_measure(
            self.header, params_dict, absorbance_ordering, self.HEADER_ABSORBANCE
        )

    def _print_blank(self, record: HistoricalRecord):
        blank_ordering = [self.PARAM_ABSORBANCE_LITERAL, self.PARAM_TIME_LITERAL]

        measure: ConcentrationBlankMeasured = record.measure

        absorbance_value = format_number_for_presentation(measure.absorbance.value)
        params_dict = self._get_params_dict(absorbance_value)

        self._print_measure(record.technique_name, params_dict, blank_ordering, self.HEADER_BLANK)

    def _print_sample(self, record: HistoricalRecord,
                      technique_definition: TechniqueDefinition):
        sample_ordering = [
            self.PARAM_CONCENTRATION_LITERAL, self.PARAM_ABSORBANCE_LITERAL, self.PARAM_SAMPLE_ID_LITERAL,
            self.PARAM_TIME_LITERAL
        ]

        measure: ConcentrationSampleMeasured = record.measure

        absorbance_value = format_number_for_presentation(measure.absorbance.value)
        param_value_units_arrays = [
            (self.PARAM_CONCENTRATION_LITERAL, format_number_for_presentation(measure.concentration.value), technique_definition.sample_units),
        ]
        if record.sample_id is not None:
            param_value_units_arrays.append((self.PARAM_SAMPLE_ID_LITERAL, record.sample_id.serialize(), None))
        params_dict = self._get_params_dict(absorbance_value, param_value_units_arrays)

        self._print_measure(record.technique_name, params_dict, sample_ordering)

    def _print_quality_control(self, record: HistoricalRecord,
                               technique_definition: TechniqueDefinition):
        param_result_literal = 'result:'
        param_level_literal = 'level:'
        param_upper_limit_literal = 'upper limit:'
        param_lower_limit_literal = 'lower limit:'
        param_lot_literal = 'LOT:'

        quality_control_ordering = [
            self.PARAM_CONCENTRATION_LITERAL, self.PARAM_ABSORBANCE_LITERAL, param_result_literal,
            param_level_literal, param_upper_limit_literal, param_lower_limit_literal, param_lot_literal,
            self.PARAM_TIME_LITERAL
        ]

        measure: QualityControlMeasured = record.measure

        absorbance_value = format_number_for_presentation(measure.absorbance.value)
        concentration_value = format_number_for_presentation(measure.concentration.value)
        param_value_units_arrays = [
            (self.PARAM_CONCENTRATION_LITERAL, concentration_value, technique_definition.sample_units),
            (param_result_literal, f"{'Compliant' if measure.compliant else 'FAIL'}", None),
            (param_level_literal, measure.quality_control_level, None),
            (param_upper_limit_literal, measure.success_upper_limit.value, technique_definition.sample_units),
            (param_lower_limit_literal, measure.success_lower_limit.value, technique_definition.sample_units),
            (param_lot_literal, measure.quality_control_lot, None),
        ]
        params_dict = self._get_params_dict(absorbance_value, param_value_units_arrays)

        self._print_measure(
            record.technique_name, params_dict, quality_control_ordering, self.HEADER_QUALITY_CONTROL
        )

    def _print_calibration(self, record: HistoricalRecord,
                           technique_definition: TechniqueDefinition):
        param_point_literal = 'point:'
        param_factors_literal = 'factors:'

        calibration_ordering = [
            param_point_literal, self.PARAM_CONCENTRATION_LITERAL, self.PARAM_ABSORBANCE_LITERAL,
            param_factors_literal, self.PARAM_TIME_LITERAL
        ]

        measure: ConcentrationCalibrationMeasured = record.measure

        factors = ', '.join(
            map(
                lambda x: format_number_for_presentation(x.value),
                measure.standard_factors
            )
        )

        absorbance_value = format_number_for_presentation(measure.absorbance.value)
        concentration_value = format_number_for_presentation(measure.concentration.value)
        param_value_units_arrays = [
            (self.PARAM_CONCENTRATION_LITERAL, concentration_value, technique_definition.sample_units),
            (param_point_literal, measure.calibration_point, None),
            (param_factors_literal, f"[{factors}]", None)
        ]
        params_dict = self._get_params_dict(absorbance_value, param_value_units_arrays)

        self._print_measure(
            record.technique_name, params_dict, calibration_ordering, self.HEADER_CALIBRATION
        )

    def print_historical_record(self, record: HistoricalRecord):
        if isinstance(record.measure, AbsorbanceMeasured):
            if record.measure.absorbance_reading_parameters is not None:
                self._print_absorbance_measure(
                    AbsorbanceMeasure(
                        id=record.measure.reading_id,
                        result=record.measure.absorbance_value,
                        parameters=record.measure.absorbance_reading_parameters))
            else:
                self._print_absorbance(
                    record.measure.absorbance_value, record.measure.parameters
                )
            return
        technique_definition = self.technique_definitions.by_id(record.technique_id)
        self._print_header(self.header)
        if record.reading_type == ReadingType.BLANK:
            self._print_blank(record)
        elif record.reading_type == ReadingType.SAMPLE:
            self._print_sample(record, technique_definition)
        elif record.reading_type == ReadingType.QUALITY_CONTROL:
            self._print_quality_control(record, technique_definition)
        elif record.reading_type == ReadingType.CALIBRATION:
            self._print_calibration(record, technique_definition)

    def _hydrate_to_print(self, record: dict) -> HistoricalRecord:
        try:
            return self.from_untyped_dict(HistoricalRecord, record)
        except RuntimeError as err:
            raise RuntimeError(
                f'Could not hydrate historical record to print from: {record}'
            ) from err

    def _execute_print_historical_record(self, command: PrintHistoricalRecord) \
            -> Tuple[None, List[Effect]]:
        record = self._hydrate_to_print(
            self.historical_data_repository.by_record_id(command.record_id)
        )
        self.print_historical_record(record)
        return None, [PrintingDoneEvent()]

    def _execute_print_absorbance_measure(self, command: PrintAbsorbanceMeasure) \
            -> Tuple[None, List[Effect]]:
        self._print_absorbance_measure(AbsorbanceMeasure(
            id=ReadingId(), result=command.result, parameters=command.parameters)
        )
        return None, [PrintingDoneEvent()]

    def execute(self, command: Union[PrintHistoricalRecord, PrintAbsorbanceMeasure]):
        if isinstance(command, PrintHistoricalRecord):
            return self._execute_print_historical_record(command)
        elif isinstance(command, PrintAbsorbanceMeasure):
            return self._execute_print_absorbance_measure(command)
        raise TypeError(
            f"Unexpected argument type. Expected {PrintHistoricalRecord.__name__} or "
            f"{PrintAbsorbanceMeasure.__name__}."
        )
