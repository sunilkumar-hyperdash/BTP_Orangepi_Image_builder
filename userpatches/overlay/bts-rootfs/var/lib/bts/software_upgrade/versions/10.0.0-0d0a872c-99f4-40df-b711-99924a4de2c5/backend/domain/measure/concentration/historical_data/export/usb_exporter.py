from injector import inject

from adapter.output.logging.logger import get_logger
from apps.api.app.tools import FromUntypedDict
from apps.api.config.photometer_config import BASE_USB_DRIVE_PATH
from common.cqrs.command_bus.domain.command_handler import CommandHandler
from domain.device.system.system import System
from domain.measure.concentration.historical_data.delete_historical_record import DeleteHistoricalRecord
from domain.measure.concentration.historical_data.do_query import do_query
from domain.measure.concentration.historical_data.export.data_exported_to_usb import DataExportedToUsb
from domain.measure.concentration.historical_data.export.export_data_to_usb import ExportDataToUsb
from domain.measure.concentration.historical_data.export.export_options import HistoricalDataExportFormats
from domain.measure.concentration.historical_data.export.formats.csv import CSV
from domain.measure.concentration.historical_data.export.formats.xls_tab_per_measure_type import XLSTabPerMeasureType
from domain.measure.concentration.historical_data.export.formats.xlsx_measure_book import XLSMeasureBook
from domain.measure.concentration.historical_data.export.historical_record_for_export import HistoricalRecordForExport
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.operation_id import OperationId

logger = get_logger(__name__)


class UsbExporter(CommandHandler):
    @inject
    def __init__(self, repository: HistoricalDataRepository, system: System, from_untyped_dict: FromUntypedDict):
        self.system = system
        self.repository = repository
        self.from_untyped_dict = from_untyped_dict

    def execute(self, command: ExportDataToUsb):
        records = [self._hydrate_measure(data) for data in
                   do_query(self.repository, command.filters)]
        file_to_export = f'{BASE_USB_DRIVE_PATH}{command.export_options.file_name}'

        if command.export_options.format == HistoricalDataExportFormats.CSV:
            writer = CSV(file_to_export)
            writer.write(records)
        elif command.export_options.format == HistoricalDataExportFormats.XLS_TAB_PER_MEASURE:
            writer = XLSTabPerMeasureType(file_to_export)
            writer.write(records)
        elif command.export_options.format == HistoricalDataExportFormats.XLS_MEASURE_LOG:
            writer = XLSMeasureBook(file_to_export)
            writer.write(records)
        else:
            raise RuntimeError(f'Unknown format {command.export_options.format}')

        effects = []
        if command.export_options.delete_after_dump:
            effects = [DeleteHistoricalRecord(record_id=record.id, operation_id=OperationId()) for
                       record in records]

        self.system.sync_filesystem()

        return None, [*effects,
                      DataExportedToUsb(operation_id=command.operation_id, file_name=command.export_options.file_name)]

    def _hydrate_measure(self, record: dict) -> HistoricalRecordForExport:
        try:
            return self.from_untyped_dict(HistoricalRecordForExport, record)
        except Exception as err:
            raise RuntimeError(f'Could not hydrate historical record from: {record}') from err
