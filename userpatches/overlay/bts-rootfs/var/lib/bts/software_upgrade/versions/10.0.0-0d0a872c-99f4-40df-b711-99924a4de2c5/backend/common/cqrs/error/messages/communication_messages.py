from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes
from common.cqrs.error.application_errror_response import ApplicationErrorResponse


# CODES 00200 - 00299
class CommunicationMessages:
    @staticmethod
    def communication_lost_with_photometer() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.COMMUNICATIONS,
                                        code=ApplicationErrorCodes.COMMUNICATION_LOST_WITH_PHOTOMETER.value,
                                        message="Communication has been lost with photometer. Disconnect BTS and "
                                                "check USB cable between main board and CPU. Press Confirm button to "
                                                "shutdown CPU.", critical_error=False)
