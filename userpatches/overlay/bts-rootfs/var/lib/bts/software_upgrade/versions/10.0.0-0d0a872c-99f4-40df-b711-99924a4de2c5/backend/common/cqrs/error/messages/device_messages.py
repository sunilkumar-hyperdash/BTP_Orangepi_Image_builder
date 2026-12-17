from common.cqrs.error.application_error_codes import ApplicationErrorCodes
from common.cqrs.error.application_error_types import ApplicationErrorTypes
from common.cqrs.error.application_errror_response import ApplicationErrorResponse


# CODES 00300 - 00399
class DeviceMessages:
    @staticmethod
    def pump_on_done_not_received() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.DEVICE,
                                        code=ApplicationErrorCodes.PUMP_ON_DONE_NOT_RECEIVED.value,
                                        message="There has been an issue with the aspiration process."
                                                "Please, try again")

    @staticmethod
    def peltier_fan_error() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.DEVICE,
                                        code=ApplicationErrorCodes.PELTIER_FAN_ERROR.value,
                                        message="There has been an issue with the peltier fan.")

    @staticmethod
    def heater_error() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.DEVICE,
                                        code=ApplicationErrorCodes.HEATER_ERROR.value,
                                        message="There has been an issue the peltier or temperature sensor.")

    @staticmethod
    def peltier_and_peltier_fan_error() -> ApplicationErrorResponse:
        return ApplicationErrorResponse(error_type=ApplicationErrorTypes.DEVICE,
                                        code=ApplicationErrorCodes.PELTIER_AND_PELTIER_FAN_ERROR.value,
                                        message="There has been an issue with the peltier and peltier fan.")
