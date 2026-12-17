from dataclasses import dataclass
from enum import Enum


class HistoricalDataExportFormats(Enum):
    CSV = 'CSV'
    XLS_TAB_PER_MEASURE = 'XLS_TAB_PER_MEASURE'
    XLS_MEASURE_LOG = 'XLS_MEASURE_LOG'

    def serialize(self) -> str:
        return self.name


@dataclass
class ExportOptions:
    file_name: str
    format: HistoricalDataExportFormats
    delete_after_dump: bool
