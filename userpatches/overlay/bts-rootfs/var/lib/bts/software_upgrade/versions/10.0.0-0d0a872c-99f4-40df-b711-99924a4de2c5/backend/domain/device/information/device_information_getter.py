from injector import inject

from adapter.output.ascustomdict import ascustomdict
from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.device.information.device_information import DeviceInformation
from domain.device.information.get_device_information import \
    GetDeviceInformation

logger = get_logger(__name__)


# device_tag
PRODUCTION_TAG = 'production'
PRODUCTION_BIOSYSTEMS_BCN_TAG = 'production_biosystems_bcn'
PRODUCTION_HORIBA_TAG = 'production_horiba'
PRODUCTION_ELGA_TAMA_TAG = 'production_elga_tama'
DEVELOPMENT_TAG = 'development'
TESTING_TAG = 'testing'
QA_TAG = 'qa'
CANARY_TAG = 'canary'
CANARY_BIOSYSTEMS_BCN_TAG = 'canary_biosystems_bcn'
CANARY_HORIBA_TAG = 'canary_horiba'
CANARY_ELGA_TAMA_TAG = 'canary_elga_tama'
# oem_id
BIOSYSTEMS_OEM_ID = 'biosystems'
BIOSYSTEMS_BCN_OEM_ID = 'biosystems_bcn'
HORIBA_OEM_ID = 'horiba'
ELGA_TAMA_OEM_ID = 'elga_tama'


class DeviceInformationGetter(QueryHandler):

    displayed_keys_mapping = {
        'serial_code': 'Serial number',
        'device_id': 'Device ID',
    }

    device_tag__code = {
        PRODUCTION_TAG: 1,
        PRODUCTION_HORIBA_TAG: 2,
        PRODUCTION_BIOSYSTEMS_BCN_TAG: 3,
        PRODUCTION_ELGA_TAMA_TAG: 4,
        DEVELOPMENT_TAG: 11,
        TESTING_TAG: 12,
        QA_TAG: 14,
        CANARY_TAG: 15,
        CANARY_HORIBA_TAG: 16,
        CANARY_BIOSYSTEMS_BCN_TAG: 17,
        CANARY_ELGA_TAMA_TAG: 18,
    }
    oem_id__code = {
        BIOSYSTEMS_OEM_ID: 1,
        BIOSYSTEMS_BCN_OEM_ID: 2,
        HORIBA_OEM_ID: 3,
        ELGA_TAMA_OEM_ID: 4,
    }
    default_value_code = 0

    channel_key = 'Channel'
    serial_number_key = 'Serial number'

    elga_tama_serial_number_length = 5

    @inject
    def __init__(self, device_information: DeviceInformation):
        self.device_information = device_information

    def clean(self) -> dict:
        device_information_dict = ascustomdict(self.device_information)
        return {
            self.displayed_keys_mapping[key]: device_information_dict[key]
            for key in device_information_dict.keys()
            if self.displayed_keys_mapping.get(key)
        }

    @staticmethod
    def get_channel(device_information, device_tag__code, oem_id__code, default_value) -> str:
        coded_device_tag = device_tag__code.get(
            device_information.device_tag, default_value
        )
        coded_oem_id = oem_id__code.get(
            device_information.oem_id, default_value
        )
        coded_channel = f"{coded_device_tag}.{coded_oem_id}"
        return coded_channel

    def get_serial_number(self, device_information) -> str:
        serial_number = device_information.serial_code
        if self.__is_elga_tama_oem(device_information.oem_id):
            serial_number = serial_number[-self.elga_tama_serial_number_length:].lstrip('0')
        return serial_number

    @staticmethod
    def __is_elga_tama_oem(oem_id: str) -> bool:
        return oem_id == ELGA_TAMA_OEM_ID

    def execute(self, query: GetDeviceInformation) -> dict:
        cleaned_device_information = self.clean()
        channel = self.get_channel(
            self.device_information, self.device_tag__code, self.oem_id__code, self.default_value_code
        )
        serial_number = self.get_serial_number(
            self.device_information
        )

        cleaned_device_information[self.channel_key] = channel
        cleaned_device_information[self.serial_number_key] = serial_number

        return {'device_information': cleaned_device_information}
