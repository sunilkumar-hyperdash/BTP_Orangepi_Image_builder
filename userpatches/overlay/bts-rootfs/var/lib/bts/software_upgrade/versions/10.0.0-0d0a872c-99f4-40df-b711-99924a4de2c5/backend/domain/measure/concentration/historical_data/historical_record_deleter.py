from typing import Tuple, List

from injector import inject

from common.cqrs.command_bus.domain.command_handler import CommandHandler
from domain.measure.concentration.historical_data.delete_historical_record import DeleteHistoricalRecord
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record_deleted import HistoricalRecordDeleted


class HistoricalRecordDeleter(CommandHandler):
    @inject
    def __init__(self, historical_record_repository: HistoricalDataRepository):
        self.historical_record_repository = historical_record_repository

    def execute(self, command: DeleteHistoricalRecord) -> Tuple[None, List[HistoricalRecordDeleted]]:
        historical_record = self.historical_record_repository.by_record_id(command.record_id)
        self.historical_record_repository.delete_by_id(command.record_id)

        return None, [HistoricalRecordDeleted(record_id=command.record_id,
                                              operation_id=command.operation_id,
                                              historical_record=historical_record)]
