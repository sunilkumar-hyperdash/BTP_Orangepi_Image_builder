import abc
from abc import abstractmethod


class LocalSoftwareVersionsContainer(abc.ABC):
    @abstractmethod
    def initialize_dirs(self):
        pass

    @abstractmethod
    def get_local_installed_versions(self):
        pass

    @abstractmethod
    def get_path_for_new_version(self, version_id: str) -> str:
        pass

    @abstractmethod
    def get_path_for_new_version_zip(self, version_id):
        pass

    @abstractmethod
    def get_path_for_current_version(self):
        pass

    @abstractmethod
    def get_path_for_versions(self) -> str:
        pass

    @abstractmethod
    def set_current_version(self, version_id: str, old_version_id: str):
        pass

    @abstractmethod
    def get_current_version_id(self) -> str:
        pass

    @abstractmethod
    def commit_database_current_version(self, database_url, old_version_id, new_version_id):
        pass

    @abstractmethod
    def get_current_version_firmware_commit_id(self) -> str:
        pass

    @abstractmethod
    def clean_old_versions(self, version_id: str, old_version_id: str) -> None:
        pass
