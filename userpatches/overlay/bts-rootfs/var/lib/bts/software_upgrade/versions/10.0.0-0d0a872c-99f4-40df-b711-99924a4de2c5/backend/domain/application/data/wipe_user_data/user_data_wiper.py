from typing import List, Tuple

from injector import inject

from adapter.output.database_opertations.database_operations import DatabaseOperations
from common.cqrs.command_bus.domain.command_handler import CommandHandler
from common.cqrs.effects import Event
from common.time.clock.domain.clock import Clock
from domain.application.data.wipe_user_data.user_data_wiped import UserDataWiped
from domain.application.data.wipe_user_data.wipe_user_data import WipeUserData
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository


class UserDataWiper(CommandHandler):
    @inject
    def __init__(self, historical_data_repository: HistoricalDataRepository,
                 database_operations: DatabaseOperations, clock: Clock):
        self.__database_operations = database_operations
        self.__clock = clock
        self.__historical_data_repository = historical_data_repository

    def execute(self, command: WipeUserData) -> Tuple[None, List[Event]]:
        self.__historical_data_repository.delete(self.__clock.now())
        self.__database_operations.vacuum()

        return None, [UserDataWiped(operation_id=command.operation_id)]
