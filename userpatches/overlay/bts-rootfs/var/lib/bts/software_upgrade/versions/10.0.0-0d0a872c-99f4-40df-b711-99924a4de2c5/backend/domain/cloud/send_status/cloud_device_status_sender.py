from typing import Tuple, List

from device_reporting.constants.family_type import FamilyType
from device_reporting.constants.response_type import ResponseType
from device_reporting.status_sender.entities.device_information import DeviceInformation as StatusDeviceInformation
from device_reporting.status_sender.entities.status_sender_config import StatusSenderConfig
from device_reporting.status_sender.status_sender import StatusSender
from injector import inject
from polypie import polymorphic

from adapter.output.logging.logger import get_logger
from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.actuators.actuator import Actuator
from common.cqrs.effects import Effect
from domain.cloud.send_status.commands.send_cloud_device_status import SendCloudDeviceStatus
from domain.cloud.send_status.events.send_cloud_device_status_failed import SendCloudDeviceStatusFailed
from domain.cloud.send_status.events.send_cloud_device_status_sent import SendCloudDeviceStatusSent
from domain.device.information.device_information import DeviceInformation
from domain.device.system.system import System
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer

logger = get_logger(__name__)


class CloudDeviceStatusSender(Actuator):

    @inject
    def __init__(self,
                 config: PhotometerConfig,
                 system: System,
                 device_information: DeviceInformation,
                 software_versions_container: LocalSoftwareVersionsContainer):
        self.config = config
        self.system = system
        self.device_information = device_information
        self.software_versions_container = software_versions_container
        self.__get_release_version = software_versions_container.get_current_version_id()

    @polymorphic
    def execute(self, effect: SendCloudDeviceStatus) -> Tuple[None, List[Effect]]:
        if not self.system.is_connected_to_internet():
            logger.warning("Device is not connected to the internet. Cannot send device status to cloud.")
            return (None,
                    [SendCloudDeviceStatusFailed(
                        message="Device is not connected to the internet. Cannot send device status to cloud.")])
        
        config = StatusSenderConfig(
            base_url=self.config.cloud_api_url,
            timeout=30,
            max_retries=1
        )
        status_sender = StatusSender(config=config)
        status_device_information = StatusDeviceInformation(
            serial_code=self.device_information.serial_code,
            family_type=FamilyType.BTS,
            name=self.device_information.oem_id,
            cpu_id=self.device_information.device_id.serialize(),
            channel=self.device_information.device_tag,
            software_version=self.__get_release_version,
            docker_version="",
            running_in_docker_container=False
        )
        try:
            response = status_sender.send_status(device_information=status_device_information)
        except Exception as e:
            logger.warning("Exception occurred while sending device status to cloud: %s", str(e))
            return (None,
                    [SendCloudDeviceStatusFailed(
                        message=f"Exception occurred while sending device status to cloud: {str(e)}")])
        if not response:
            logger.warning("Failed to send device status to cloud. Response is None")
            return (None,
                    [SendCloudDeviceStatusFailed(
                        message="Failed to send device status to cloud. Response is None")])
        if response.type == ResponseType.ERROR.value:
            logger.warning("Failed to send device status to cloud. Status: %s, Detail: %s, Instance: %s",
                           response.status, response.detail, response.instance)
            return (None,
                    [SendCloudDeviceStatusFailed(
                        message=(
                            f"Failed to send device status to cloud. "
                            f"Status: {response.status}. "
                            f"Detail: {response.detail}."
                            f"{f' Instance: {response.instance}' if response.instance else ''}"
                        )
                    )])
        logger.info("Device status sent to cloud successfully. Instance: %s", response.instance)
        return (None,
                [SendCloudDeviceStatusSent(
                    message="Device status sent to cloud successfully",
                    body=response.instance
                )])
