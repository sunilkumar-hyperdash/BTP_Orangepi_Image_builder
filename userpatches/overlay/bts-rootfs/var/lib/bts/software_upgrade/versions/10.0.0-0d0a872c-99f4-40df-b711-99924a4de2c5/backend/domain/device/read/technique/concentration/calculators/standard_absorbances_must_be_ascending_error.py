from common.cqrs.error.application_error_codes import ApplicationErrorCodes


class StandardAbsorbancesMustBeInAscendingOrderError(RuntimeError):
    code: ApplicationErrorCodes

    def __init__(self, absorbance_list):
        super().__init__(
            "Absorbances must be in strictly ascending order! {}".format(absorbance_list))
        self.code = ApplicationErrorCodes.STANDARD_ABSORBANCES_MUST_BE_IN_ASCENDING_ORDER
