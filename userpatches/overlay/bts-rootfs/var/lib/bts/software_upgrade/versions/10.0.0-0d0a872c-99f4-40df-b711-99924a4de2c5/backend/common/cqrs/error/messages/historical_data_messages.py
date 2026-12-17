from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes
from common.cqrs.error.application_errror_response import ApplicationErrorResponse


# CODES 00100 - 00199
class HistoricalDataMessages:
    @staticmethod
    def search_by_extended_criteria() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.HISTORICAL_DATA,
                                        code=ApplicationErrorCodes.HISTORICAL_DATA_SEARCH_EXTENDED_CRITERIA.value,
                                        message="Search by extended criteria failed")
