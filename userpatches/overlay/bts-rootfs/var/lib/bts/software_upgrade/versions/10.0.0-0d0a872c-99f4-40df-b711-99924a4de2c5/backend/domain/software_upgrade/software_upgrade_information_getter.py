from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from domain.software_upgrade.get_software_upgrade_information_query import GetSoftwareUpgradeInformationQuery
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer
from domain.software_upgrade.software_upgrade_checker import SoftwareUpgradeChecker

logger = get_logger(__name__)


class SoftwareUpgradeInformationGetter(QueryHandler):
    @inject
    def __init__(self,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 software_upgrade_checker: SoftwareUpgradeChecker):
        self.__software_versions_container = software_versions_container
        self.__software_upgrade_checker = software_upgrade_checker

    def execute(self, query: GetSoftwareUpgradeInformationQuery) -> dict:
        current_version_id = self.__software_versions_container.get_current_version_id()
        upgrade_available, metadata = self.__software_upgrade_checker.check_for_updates()
        if metadata is None:
            return {'current_version_id': current_version_id, 'new_version_id': None,
                    'internet_or_usb_drive_detected': False}
        if not metadata:
            return {'current_version_id': current_version_id, 'new_version_id': None,
                    'internet_or_usb_drive_detected': True}
        if not upgrade_available:
            return {'current_version_id': current_version_id, 'new_version_id': None,
                    'internet_or_usb_drive_detected': True}
        return {'current_version_id': current_version_id, 'new_version_id': metadata['id'],
                'internet_or_usb_drive_detected': True}
