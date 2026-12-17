from typing import List

from injector import inject

from apps.api.config.photometer_config import PhotometerConfig
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer

CURRENT_VERSION_FIRMWARE_COMMIT_ID = "some_firmware_version_commit_id"
VERSION_ID = "some_version"


class FakeLocalSoftwareVersionsContainer(LocalSoftwareVersionsContainer):
    @inject
    def __init__(self, config: PhotometerConfig):
        self.versions_base_dir = f'{config.software_upgrade_base_dir}/versions'
        self.zips_base_dir = f'{config.software_upgrade_base_dir}/zips'
        self.get_local_installed_versions_should_return_value = None
        self.version_id = VERSION_ID
        self.current_version_firmware_commit_id = CURRENT_VERSION_FIRMWARE_COMMIT_ID

    def initialize_dirs(self):
        pass

    def get_local_installed_versions(self) -> List[str]:
        return [self.get_local_installed_versions_should_return_value]

    def get_path_for_versions(self) -> str:
        return self.versions_base_dir

    def get_path_for_new_version(self, version_id: str) -> str:
        return f'{self.versions_base_dir}/{version_id}'

    def get_path_for_new_version_zip(self, version_id: str) -> str:
        return f'{self.zips_base_dir}/{version_id}.zip'

    def get_path_for_current_version(self) -> str:
        return f'{self.versions_base_dir}/current'

    def get_local_installed_versions_should_return(self, version_id: str):
        self.get_local_installed_versions_should_return_value = version_id

    def set_current_version(self, version_id: str, old_version_id: str):
        self.version_id = version_id

    def get_current_version_id(self) -> str:
        return self.version_id

    def commit_database_current_version(self, database_url, old_version_id, new_version_id):
        pass

    def get_current_version_firmware_commit_id(self) -> str:
        return self.current_version_firmware_commit_id

    def clean_old_versions(self, version_id: str, old_version_id: str) -> None:
        pass
