import os
import shutil
from re import sub
from shutil import copyfile
from typing import List

from injector import inject

from adapter.output.logging.logger import get_logger
from apps.api.config.photometer_config import PhotometerConfig
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer

logger = get_logger(__name__)

VERSION_FOLDER = "versions"
ZIP_FOLDER = "zips"
CURRENT_VERSION_FOLDER = "current"
FIRMWARE_FOLDER = "firmware"
FIRMWARE_VERSION_COMMIT_ID_FILE = "commit_id"


class FilesystemTransaction:
    def __enter__(self) -> None:
        return None

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        os.sync()


class RealLocalSoftwareVersionsContainer(LocalSoftwareVersionsContainer):
    @inject
    def __init__(self, config: PhotometerConfig):
        self.versions_base_dir = os.path.join(config.software_upgrade_base_dir, VERSION_FOLDER)
        self.zips_base_dir = os.path.join(config.software_upgrade_base_dir, ZIP_FOLDER)
        self.frontend_base_dir = config.upgrade_frontend_base_dir
        self.database_base_dir = os.path.dirname(self.__clean_database_url(config.database_url))
        self.database_basename = os.path.basename(self.__clean_database_url(config.database_url))
        logger.debug(f'RealLocalSoftwareVersionsContainer initializing {self.versions_base_dir}')

    def initialize_dirs(self):
        with self.__filesystem_transaction():
            os.makedirs(self.versions_base_dir, exist_ok=True)
            os.makedirs(self.zips_base_dir, exist_ok=True)
            os.makedirs(self.frontend_base_dir, exist_ok=True)

    def get_local_installed_versions(self) -> List[str]:
        return os.listdir(self.versions_base_dir)

    def get_local_databases_files(self) -> List[str]:
        return os.listdir(self.database_base_dir)

    def get_local_zips(self) -> List[str]:
        return os.listdir(self.zips_base_dir)

    def get_path_for_versions(self) -> str:
        return self.versions_base_dir

    def get_path_for_new_version(self, version_id: str) -> str:
        return os.path.join(self.versions_base_dir, f'{version_id}')

    def get_path_for_new_version_zip(self, version_id: str) -> str:
        return os.path.join(self.zips_base_dir, f'{version_id}.zip')

    def get_path_for_current_version(self) -> str:
        return os.path.join(self.versions_base_dir, CURRENT_VERSION_FOLDER)

    def set_current_version(self, version_id: str, old_version_id: str):
        with self.__filesystem_transaction():
            os.unlink(self.get_path_for_current_version())
            os.symlink(self.get_path_for_new_version(version_id), self.get_path_for_current_version())

            installed_versions = self.get_local_installed_versions()
            versions_to_keep = [CURRENT_VERSION_FOLDER, version_id, old_version_id]
            versions_to_remove = [x for x in installed_versions if x not in versions_to_keep]
            for version_to_remove in versions_to_remove:
                # Not really new version path, but...
                shutil.rmtree(path=self.get_path_for_new_version(version_to_remove), ignore_errors=True)

    def get_current_version_id(self) -> str:
        return os.path.basename(os.readlink(self.get_path_for_current_version()))

    def commit_database_current_version(self, database_url, old_version_id, new_version_id):
        if database_url[:5] != "file:":
            raise RuntimeError(f'database_url must be configured to use filesystem: {database_url}')
        database_file = database_url.replace("file://", "")
        database_bak_file = f'{database_file}.bak.{old_version_id}'
        if not os.path.exists(database_bak_file):
            copyfile(database_file, database_bak_file)
        copyfile(f'/tmp/bts-{new_version_id}.db', database_file)

    def get_current_version_firmware_commit_id(self) -> str:
        current_version_folder = self.get_path_for_current_version()
        firmware_folder = os.path.join(current_version_folder, FIRMWARE_FOLDER)
        firmware_version_commit_id_file = os.path.join(firmware_folder, FIRMWARE_VERSION_COMMIT_ID_FILE)
        if not os.path.exists(firmware_folder):
            logger.warning(f"FWVersionChecker: firmware_folder: {firmware_folder} does not exist")
            return ""
        if not os.path.exists(firmware_version_commit_id_file):
            logger.warning(f"FWVersionChecker: firmware_version_commit_id_file: {firmware_version_commit_id_file} "
                           f"does not exist")
            return ""
        with open(firmware_version_commit_id_file, "r") as file:
            version_commit_id = file.read()
            if version_commit_id:
                version_commit_id = version_commit_id.strip().replace("\n", "").replace("\r", "")
            return version_commit_id

    def clean_old_versions(self, version_id: str, old_version_id: str) -> None:
        with self.__filesystem_transaction():
            self.__clean_old_code_versions(old_version_id, version_id)
            self.__clean_old_databases_versions(old_version_id)
            self.__clean_zips()

    def __clean_old_code_versions(self, old_version_id, version_id):
        installed_versions = self.get_local_installed_versions()
        versions_to_keep = ["current", version_id, old_version_id]
        versions_to_remove = [x for x in installed_versions if x not in versions_to_keep]
        for version_to_remove in versions_to_remove:
            paths = self.get_path_for_new_version(version_to_remove)
            logger.debug(f"Removing old version {paths}")
            # Not really new version path, but...
            shutil.rmtree(path=paths, ignore_errors=True)

    def __clean_old_databases_versions(self, old_version_id):
        database_files = self.get_local_databases_files()
        database_name = self.database_basename
        previous_database_name = self.__database_bak_file(database_name, old_version_id)
        database_files_to_keep = [database_name, previous_database_name]
        database_files_to_remove = [x for x in database_files if x not in database_files_to_keep]
        for database_file_to_remove in database_files_to_remove:
            logger.debug(f"Removing old database: {self.database_base_dir}/{database_file_to_remove}")
            os.unlink(f'{self.database_base_dir}/{database_file_to_remove}')

    def __clean_zips(self):
        zips_files = self.get_local_zips()
        for zip_file in zips_files:
            logger.debug(f"Removing old zip: {zip_file}")
            os.unlink(f'{self.zips_base_dir}/{zip_file}')

    @staticmethod
    def __filesystem_transaction() -> FilesystemTransaction:
        return FilesystemTransaction()

    @staticmethod
    def __database_bak_file(database_file, version_id):
        database_bak_file = f'{database_file}.bak.{version_id}'
        return database_bak_file

    @staticmethod
    def __clean_database_url(database_url):
        return sub(r'^file:(\/)*', '/', database_url)
