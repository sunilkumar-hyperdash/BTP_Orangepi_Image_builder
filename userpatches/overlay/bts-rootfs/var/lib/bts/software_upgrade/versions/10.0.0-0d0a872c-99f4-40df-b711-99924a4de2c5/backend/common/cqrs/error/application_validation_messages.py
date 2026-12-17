from common.cqrs.error.messages.communication_messages import CommunicationMessages
from common.cqrs.error.messages.device_messages import DeviceMessages
from common.cqrs.error.messages.historical_data_messages import HistoricalDataMessages
from common.cqrs.error.messages.utilities_messages import UtilitiesMessages


class AppValidationMessages:
    @staticmethod
    def communication():
        return CommunicationMessages

    @staticmethod
    def device():
        return DeviceMessages

    @staticmethod
    def historical_data():
        return HistoricalDataMessages

    @staticmethod
    def utilities():
        return UtilitiesMessages
