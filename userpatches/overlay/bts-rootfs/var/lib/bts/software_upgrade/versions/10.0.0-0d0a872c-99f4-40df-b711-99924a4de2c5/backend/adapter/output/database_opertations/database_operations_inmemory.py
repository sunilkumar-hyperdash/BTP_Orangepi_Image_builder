from adapter.output.database_opertations.database_operations import DatabaseOperations
from adapter.output.logging.logger import get_logger

logger = get_logger(__name__)


class DatabaseOperationsInMemory(DatabaseOperations):
    def vacuum(self):
        logger.info('VACUUMing')

    def disable_writes(self):
        logger.info('Disabling writes')

    def truncate_all_business_tables(self):
        logger.info('Truncating all business tables')
