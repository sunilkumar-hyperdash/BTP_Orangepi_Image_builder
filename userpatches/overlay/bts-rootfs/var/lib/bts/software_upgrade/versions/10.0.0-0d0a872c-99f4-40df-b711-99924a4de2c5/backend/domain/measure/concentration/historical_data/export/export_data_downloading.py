from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.measure.concentration.historical_data.export.export_options import ExportOptions
from domain.measure.concentration.historical_data.historical_data_filters import HistoricalDataFilters
from domain.operation_id import OperationId


@dataclass(frozen=True)
class ExportDataDownloading(Command):
    operation_id: OperationId
    export_options: ExportOptions
    filters: HistoricalDataFilters
