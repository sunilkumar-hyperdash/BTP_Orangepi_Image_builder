from typing import List

import xlsxwriter

from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.export.formats.formats_common import \
    get_row_values_calibration, get_row_values_quality_control, get_row_values_sample, \
    get_row_values_blank, ReadingDataGetter, DataExporter


class XLSTabPerMeasureType(DataExporter):

    quality_control_attr__header_mapping = {
        'reading_type': 'measure type',
        'level': 'level',
        'technique_name': 'analyte',
        'concentration': 'concentration',
        'sample_units': 'units',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time',
        'compliance': 'result',
        'lower_limit': 'lower limit',
        'upper_limit': 'higher limit'
    }
    calibration_attr__header_mapping = {
        'reading_type': 'measure type',
        'calibration_point': 'point',
        'technique_name': 'analyte',
        'standard_factors': 'factor',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
    }
    blank_attr__header_mapping = {
        'reading_type': 'measure type',
        'technique_name': 'analyte',
        'absorbance': 'absorbance',
        'occurred_at_date': 'date',
        'occurred_at_time': 'time'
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
        'normality': 'comments'
    }

    allowed_reading__data_getter = {
        ReadingType.QUALITY_CONTROL: ReadingDataGetter(
            get_row_values_quality_control, list(quality_control_attr__header_mapping.keys())
        ),
        ReadingType.CALIBRATION: ReadingDataGetter(
            get_row_values_calibration, list(calibration_attr__header_mapping.keys())
        ),
        ReadingType.BLANK: ReadingDataGetter(
            get_row_values_blank, list(blank_attr__header_mapping.keys())
        ),
        ReadingType.SAMPLE: ReadingDataGetter(
            get_row_values_sample, list(sample_attr__header_mapping.keys())
        )
    }

    def __init__(self, file: str):
        self.file = file
        self.workbook = xlsxwriter.Workbook(self.file)
        self.bold = self.workbook.add_format({'bold': True})

    def write(self, data):
        calibrations = []
        quality_controls = []
        blanks = []
        samples = []
        for record in data:
            if record.reading_type not in self.allowed_reading__data_getter.keys():
                continue
            if record.reading_type == ReadingType.CALIBRATION:
                calibrations.append(record)
            elif record.reading_type == ReadingType.QUALITY_CONTROL:
                quality_controls.append(record)
            elif record.reading_type == ReadingType.BLANK:
                blanks.append(record)
            elif record.reading_type == ReadingType.SAMPLE:
                samples.append(record)
            else:
                self.log_unsupported_reading('XLSTabPerMeasure', record.reading_type)

        self.create_worksheet_for('quality control', quality_controls)
        self.create_worksheet_for('calibrations', calibrations)
        self.create_worksheet_for('blanks', blanks)
        self.create_worksheet_for('samples', samples)

        self.workbook.close()

    def get_headers(self, reading_type: ReadingType) -> List:
        if reading_type == ReadingType.QUALITY_CONTROL:
            return list(self.quality_control_attr__header_mapping.values())
        elif reading_type == ReadingType.CALIBRATION:
            return list(self.calibration_attr__header_mapping.values())
        elif reading_type == ReadingType.BLANK:
            return list(self.blank_attr__header_mapping.values())
        elif reading_type == ReadingType.SAMPLE:
            return list(self.sample_attr__header_mapping.values())
        elif reading_type == ReadingType.ABSORBANCE_SAMPLE:
            return list(self.absorbance_sample_attr__header_mapping.values())

    def create_worksheet_for(self, name, measures):
        if not measures:
            return
        current_worksheet = self.workbook.add_worksheet(name)
        headers = self.get_headers(measures[0].reading_type)
        current_worksheet.write_row(0, 0, headers, self.bold)
        for row_number, row_data in enumerate(measures, start=1):
            reading_data_getter = \
                self.allowed_reading__data_getter[row_data.reading_type]
            data_getter_method = reading_data_getter.method
            ordered_keys = reading_data_getter.ordered_keys
            row_to_write = self.get_row_data(row_data, data_getter_method, ordered_keys)
            current_worksheet.write_row(row_number, 0, row_to_write)
