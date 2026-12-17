import csv
from typing import List

from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.export.formats.formats_common import \
    get_row_values_quality_control, get_row_values_sample, ReadingDataGetter, \
    DataExporter


class CSV(DataExporter):

    ordered_headers = [
        'measure type', 'id', 'analyte', 'result', 'units', 'absorbance', 'date',
        'time'
    ]

    quality_control_attr__header_mapping = {
        'reading_type': 'measure type',
        'level': 'id',
        'technique_name': 'analyte',
        'concentration': 'result',
        'sample_units': 'units',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time',
        'compliance': '',
        'lower_limit': '',
        'upper_limit': ''
    }

    sample_attr__header_mapping = {
        'reading_type': 'measure type',
        'sample_id': 'id',
        'technique_name': 'analyte',
        'concentration': 'result',
        'sample_units': 'units',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time',
        'normality': '',
    }

    allowed_reading__data_getter = {
        ReadingType.QUALITY_CONTROL: ReadingDataGetter(
            get_row_values_quality_control, list(quality_control_attr__header_mapping.keys())
        ),
        ReadingType.SAMPLE: ReadingDataGetter(
            get_row_values_sample, list(sample_attr__header_mapping.keys())
        )
    }

    reading_type__default_values = {
        ReadingType.SAMPLE: {'sample_id': ''}
    }

    def __init__(self, file: str):
        self.file_name = file

    def write(self, data):
        with open(self.file_name, mode='w') as file:
            writer = csv.writer(file, delimiter='\t')
            writer.writerow(self.ordered_headers)
            for row in data:
                if row.reading_type not in self.allowed_reading__data_getter.keys():
                    self.log_unsupported_reading('CSV', row.reading_type)
                    continue

                reading_data_getter = \
                    self.allowed_reading__data_getter[row.reading_type]
                data_getter_method = reading_data_getter.method
                ordered_keys = reading_data_getter.ordered_keys
                row_to_write = self.get_row_data(row, data_getter_method, ordered_keys)
                writer.writerow(row_to_write)

