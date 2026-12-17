from typing import List

import xlsxwriter

from common.tools.array import flatten
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.export.formats.formats_common import \
    ABSORBANCE_UNITS, DataExporter, ReadingDataGetter, \
    get_row_values_quality_control_with_replicas, \
    get_row_values_calibration_with_replicas, get_row_values_sample_with_replicas, \
    get_row_values_blank_with_replicas, get_row_values_absorbance_sample_with_replicas


class XLSMeasureBook(DataExporter):

    ordered_headers = [
        'measure type', 'id', 'replica', 'analyte', 'result', 'units',
        'absorbance', 'date', 'time'
    ]

    quality_control_extra_headers = ['QC low level', 'QC high level']

    quality_control_attr__header_mapping = {
        'reading_type': 'measure type',
        'level': 'id',
        'replica_number': 'replica',
        'technique_name': 'analyte',
        'concentration': 'result',
        'sample_units': 'units',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time',
        'lower_limit': 'QC low level',
        'upper_limit': 'QC high level'
    }
    calibration_attr__header_mapping = {
        'reading_type': 'measure type',
        'calibration_point': 'id',
        'replica_number': 'replica',
        'technique_name': 'analyte',
        'replica_result': 'result',
        'sample_units': 'units',
        'replica_absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
    }
    blank_attr__header_mapping = {
        'reading_type': 'measure_type',
        'sample_id': 'id',
        'replica_number': 'replica',
        'technique_name': 'analyte',
        'replica_result': 'result',
        'sample_units': 'units',
        'replica_absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
    }
    sample_attr__header_mapping = {
        'reading_type': 'measure type',
        'sample_id': 'id',
        'replica_number': 'number',
        'technique_name': 'analyte',
        'replica_result': 'result',
        'sample_units': 'units',
        'replica_absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
    }
    absorbance_sample_attr__header_mapping = {
        'reading_type': 'measure type',
        'sample_id': 'id',
        'replica_number': 'number',
        'technique_name': 'analyte',
        'replica_result': 'result',
        'sample_units': 'units',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
    }

    reading_type__default_values = {
        ReadingType.QUALITY_CONTROL: {'replica_number': 1},
        ReadingType.BLANK: {'sample_id': '', 'replica_result': '', 'sample_units': ''},
        ReadingType.ABSORBANCE_SAMPLE: {
            'replica_number': 1, 'replica_result': '', 'sample_units': ABSORBANCE_UNITS
        }
    }

    allowed_reading__data_getter = {
        ReadingType.QUALITY_CONTROL: ReadingDataGetter(
            get_row_values_quality_control_with_replicas,
            list(quality_control_attr__header_mapping.keys())
        ),
        ReadingType.CALIBRATION: ReadingDataGetter(
            get_row_values_calibration_with_replicas,
            list(calibration_attr__header_mapping.keys())
        ),
        ReadingType.BLANK: ReadingDataGetter(
            get_row_values_blank_with_replicas, list(blank_attr__header_mapping.keys())
        ),
        ReadingType.SAMPLE: ReadingDataGetter(
            get_row_values_sample_with_replicas, list(sample_attr__header_mapping.keys())
        ),
        ReadingType.ABSORBANCE_SAMPLE: ReadingDataGetter(
            get_row_values_absorbance_sample_with_replicas,
            list(absorbance_sample_attr__header_mapping.keys())
        )
    }

    def __init__(self, file: str):
        self.file = file
        self.workbook = xlsxwriter.Workbook(self.file)
        self.bold = self.workbook.add_format({'bold': True})

    def get_headers(self, readings_types: List) -> List:
        if ReadingType.QUALITY_CONTROL in readings_types:
            return self.ordered_headers + self.quality_control_extra_headers
        return self.ordered_headers

    def write(self, data):
        current_worksheet = self.workbook.add_worksheet('measures')
        readings_types = [reading.reading_type for reading in data]
        headers = self.get_headers(readings_types)
        current_worksheet.write_row(0, 0, headers, self.bold)

        rows = self.get_rows(data)
        for row, row_data in enumerate(rows, start=1):
            current_worksheet.write_row(row, 0, row_data)

        self.workbook.close()

    def get_rows(self, data):
        total_info = []
        for row in data:
            if row.reading_type not in self.allowed_reading__data_getter.keys():
                self.log_unsupported_reading('XLSX Book', row.reading_type)
                continue

            reading_data_getter = \
                self.allowed_reading__data_getter[row.reading_type]
            data_getter_method = reading_data_getter.method
            ordered_keys = reading_data_getter.ordered_keys

            total_info.append(self.get_row_data(row, data_getter_method, ordered_keys))
        return flatten(total_info)
