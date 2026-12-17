from collections import namedtuple
from typing import Callable, Dict, List, Union

from adapter.output.logging.logger import get_logger
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.export.formats import DECIMALS_PRECISION, NOT_COMPLIANT, COMPLIANT, \
    NORMAL, NOT_NORMAL, ABSORBANCE_UNITS
from domain.measure.concentration.historical_data.export.historical_record_for_export import \
    HistoricalRecordForExport
from domain.printing.format_for_presentation import format_number_for_presentation


logger = get_logger(__name__)


ReadingDataGetter = namedtuple('ReadingDataGetter', ['method', 'ordered_keys'])


def _get_common_values(row: HistoricalRecordForExport) -> Dict:
    occurred_at_date = row.occurred_at.date().isoformat()
    occurred_at_time = row.occurred_at.time().isoformat()
    sample_id = getattr(row, 'sample_id', None)
    sample_id_contents = sample_id.contents if sample_id else ''

    return {
        'reading_type': row.reading_type.serialize(),
        'occurred_at_date': occurred_at_date,
        'occurred_at_time': occurred_at_time,
        'technique_name': row.technique_name,
        'sample_id': sample_id_contents
    }


def _get_default_replicas(row_info: Dict) -> List:
    row_info['replica_number'] = None
    row_info['replica_result'] = None
    row_info['replica_absorbance'] = None

    return [row_info]


def _get_replicas_values(common_info_dict: Dict, measure_replicas: List,
                         result_attribute: str, absorbance_attribute: str) -> List:
    rows_values = []
    for iteration, replica in enumerate(measure_replicas, 1):
        try:
            replica_number = replica.number
        except AttributeError:
            replica_number = iteration

        replica_result = getattr(replica, result_attribute)
        replica_absorbance = getattr(replica, absorbance_attribute)

        replicas_values = {
            'replica_number': replica_number,
            'replica_result': format_number_for_presentation(
                replica_result.serialize()
            ),
            'replica_absorbance': format_number_for_presentation(
                replica_absorbance.serialize(), DECIMALS_PRECISION
            )
        }
        rows_values.append({**common_info_dict, **replicas_values})
    return rows_values


def get_row_values_quality_control(row: HistoricalRecordForExport) -> Dict:
    quality_control_dict = _get_common_values(row)

    compliance = COMPLIANT if row.measure.compliant else NOT_COMPLIANT
    quality_control_dict['compliance'] = compliance
    quality_control_dict['level'] = row.measure.quality_control_level
    quality_control_dict['lower_limit'] = row.measure.success_lower_limit.value
    quality_control_dict['upper_limit'] = row.measure.success_upper_limit.value
    quality_control_dict['sample_units'] = row.measure.sample_units
    quality_control_dict['concentration'] = format_number_for_presentation(
        row.measure.concentration.serialize()
    )
    quality_control_dict['absorbance'] = format_number_for_presentation(
        row.measure.absorbance.serialize(), DECIMALS_PRECISION
    )

    return quality_control_dict


def get_row_values_quality_control_with_replicas(row: HistoricalRecordForExport) -> List:
    quality_control_dict = get_row_values_quality_control(row)
    return _get_default_replicas(quality_control_dict)


def get_row_values_calibration(row: HistoricalRecordForExport) -> Dict:
    calibration_dict = _get_common_values(row)
    calibration_dict['calibration_point'] = row.measure.calibration_point
    calibration_dict['standard_factors'] = row.measure.standard_factors.__str__()
    calibration_dict['sample_units'] = row.measure.sample_units
    calibration_dict['absorbance'] = format_number_for_presentation(
        row.measure.absorbance.serialize(), DECIMALS_PRECISION
    )
    return calibration_dict


def get_row_values_calibration_with_replicas(row: HistoricalRecordForExport) -> List:
    row_dict = get_row_values_calibration(row)
    replica_result_attribute = 'concentration'
    replica_absorbance_attribute = 'absorbance'
    return _get_replicas_values(
        row_dict, row.measure.replicas, replica_result_attribute, replica_absorbance_attribute
    )


def get_row_values_sample(row: HistoricalRecordForExport) -> Dict:
    sample_dict = _get_common_values(row)
    normality = NORMAL if row.measure.normal else NOT_NORMAL
    sample_dict['normality'] = normality
    sample_dict['sample_units'] = row.measure.sample_units
    sample_dict['concentration'] = format_number_for_presentation(
        row.measure.concentration.serialize()
    )
    sample_dict['absorbance'] = format_number_for_presentation(
        row.measure.absorbance.serialize(), DECIMALS_PRECISION
    )
    return sample_dict


def get_row_values_sample_with_replicas(row: HistoricalRecordForExport) -> List:
    row_dict = get_row_values_sample(row)
    replica_result_attribute = 'result'
    replica_absorbance_attribute = 'absorbance'
    return _get_replicas_values(
        row_dict, row.measure.replicas, replica_result_attribute, replica_absorbance_attribute
    )


def get_row_values_blank(row: HistoricalRecordForExport) -> Dict:
    blank_dict = _get_common_values(row)
    blank_dict['absorbance'] = format_number_for_presentation(
        row.measure.absorbance.serialize(), DECIMALS_PRECISION
    )
    return blank_dict


def get_row_values_blank_with_replicas(row: HistoricalRecordForExport) -> List:
    row_dict = get_row_values_blank(row)
    replica_result_attribute = 'result'
    replica_absorbance_attribute = 'result'
    return _get_replicas_values(
        row_dict, row.measure.replicas, replica_result_attribute, replica_absorbance_attribute
    )


def get_row_values_absorbance_sample(row: HistoricalRecordForExport) -> Dict:
    absorbance_sample_dict = _get_common_values(row)
    absorbance_sample_dict['sample_units'] = ABSORBANCE_UNITS
    absorbance_sample_dict['absorbance'] = format_number_for_presentation(
        # Take care! The absorbance attribute is different here!
        row.measure.absorbance_value.serialize(), DECIMALS_PRECISION
    )
    try:
        wavelength_string = \
            f'{row.measure.absorbance_reading_parameters.main_wavelength} ' \
            f'{row.measure.absorbance_reading_parameters.reference_wavelength if row.measure.absorbance_reading_parameters.reference_wavelength else ""}'.strip()
    except AttributeError:
        wavelength_string = ''
    absorbance_sample_dict['technique_name'] = f"{absorbance_sample_dict['technique_name']} {wavelength_string}".strip()
    return absorbance_sample_dict


def get_row_values_absorbance_sample_with_replicas(row: HistoricalRecordForExport) -> List:
    row_dict = get_row_values_absorbance_sample(row)
    return _get_default_replicas(row_dict)


def get_ordered_values(row_dict: Dict, ordered_keys: List, default_values: Dict = None) -> List:
    ordered_row = []
    for key in ordered_keys:
        if default_values and key in default_values:
            ordered_row.append(default_values[key])
            continue
        try:
            mapped_value = row_dict[key]
        except KeyError:
            continue
        ordered_row.append(mapped_value)
    return ordered_row


class DataExporter:

    quality_control_attr__header_mapping = {}
    calibration_attr__header_mapping = {}
    blank_attr__header_mapping = {}
    sample_attr__header_mapping = {}
    absorbance_sample_attr__header_mapping = {}

    reading_type__default_values = {}

    def get_row_data(self, row: HistoricalRecordForExport,
                     reading_data_getter: Callable, ordered_keys: List) -> List:
        raw_data = reading_data_getter(row)
        default_values = self.reading_type__default_values.get(row.reading_type)

        if isinstance(raw_data, list): # When working with replicas
            return list(
                map(lambda l: get_ordered_values(l, ordered_keys, default_values), raw_data)
            )

        return get_ordered_values(raw_data, ordered_keys, default_values)

    @staticmethod
    def log_unsupported_reading(exporter_name: str, reading_type: ReadingType):
        logger.info(f'{exporter_name} exporter requested not allowed reading type: {reading_type.value}')
