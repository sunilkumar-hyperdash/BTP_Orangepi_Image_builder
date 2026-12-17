import json
import shutil
import subprocess
from dataclasses import replace

from injector import inject

from adapter.input.controller.controllers import socketio_app
from adapter.internal.device.client.serial.RealSerial import RealSerial
from apps.api.config.photometer_config import PhotometerConfig
from common.serial.serial import Serial
from domain.device.information.device_information import DeviceInformation
from domain.device.parameters.parameters_repository import DeviceParametersRepository
from domain.software_upgrade.exceptions import FileHashError, UpgradeError
from domain.software_upgrade.local_software_versions_container import LocalSoftwareVersionsContainer
from domain.software_upgrade.tools import check_hash, extract
from domain.url_fetcher.url_fetcher import URLFetcher


class RemoteSoftwareVersionsContainer:
    @inject
    def __init__(self,
                 url_fetcher: URLFetcher,
                 software_versions_container: LocalSoftwareVersionsContainer,
                 config: PhotometerConfig,
                 device_information: DeviceInformation,
                 device_parameters_repository: DeviceParametersRepository,
                 serial: Serial):
        self.device_information = device_information
        self.__device_parameters_repository = device_parameters_repository
        self.software_versions_container = software_versions_container
        self.url_fetcher = url_fetcher
        self.config = config
        # noinspection PyTypeChecker
        self.__serial: RealSerial = serial

    def download_metadata(self) -> dict:
        url = self.config.software_upgrade_base_url + '/versions.json'
        data = self.url_fetcher.fetch_data(url)
        if data is None:
            return {}
        metadata = json.loads(data)
        return next((obj for obj in metadata if obj['device_tag'] == self.device_information.device_tag), None)

    def update_to_new_versions(self,
                               version_id: str, url: str, version_hash: str):
        old_version_id = self.software_versions_container.get_current_version_id()
        try:
            self.__notify(f'New version detected. Upgrading to version {version_id}...')
            self.__notify('Fetching upgrade file...')
            zip_pathname = self.software_versions_container.get_path_for_new_version_zip(version_id)
            self.url_fetcher.download_file(url, zip_pathname)
            self.__notify('Upgrade file fetched.')

            self.__notify('Checking upgrade file hash...')
            if not check_hash(version_hash, zip_pathname):
                raise FileHashError("File hash error")
            self.__notify('Upgrade file hash OK.')

            self.__notify('Uncompressing upgrade file...')
            versions_path = self.software_versions_container.get_path_for_versions()
            extract(zip_pathname, versions_path)
            self.__notify('Upgrade file uncompressed.')

            self.__notify('Running upgrade scripts...')
            new_version_path = self.software_versions_container.get_path_for_new_version(version_id)
            environment = {
                'PATH': '/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin',
                'DEVICE_TAG': self.device_information.device_tag,
                'VERSION_ID': version_id,
                'CURRENT_VERSION_PATH': self.software_versions_container.get_path_for_current_version(),
                'NEW_VERSION_PATH': new_version_path}
            result = subprocess.run('bash ./actions.sh', shell=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    cwd=new_version_path,
                                    env=environment
                                    )
            if result.returncode != 0:
                raise UpgradeError(f'stdout: {result.stdout} stderr: {result.stderr} cwd: {new_version_path}')
            self.__notify('Upgrade scripts executed.')

            self.__notify('Final step. Committing changes...')
            self.software_versions_container.commit_database_current_version(self.config.database_url,
                                                                             old_version_id,
                                                                             version_id)
            self.__commit_code_current_version(version_id, old_version_id)
            self.__notify('Changes committed.')
            self.software_versions_container.clean_old_versions(version_id, old_version_id)
            self.__notify('Cleaning old versions...')

        except Exception as error:
            self.__ensure_new_version_is_removed(version_id)
            raise error

    def run_post_actions(self, version_id: str):
        self.__notify('Running post-install scripts...')
        self.__serial.disable(try_to_reconnect=False)
        current_version_path = self.software_versions_container.get_path_for_current_version()
        environment = {
            'PATH': '/bin:/sbin:/usr/bin:/usr/sbin:/usr/local/bin',
            'DEVICE_TAG': self.device_information.device_tag,
            'VERSION_ID': version_id,
            'CURRENT_VERSION_PATH': current_version_path}
        result = subprocess.run(
            'bash ./post_actions.sh',
            shell=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            cwd=current_version_path,
            env=environment)
        if result.returncode != 0:
            raise UpgradeError(f'stdout: {result.stdout} stderr: {result.stderr} cwd: {current_version_path}')
        self.__serial.enable()
        device_parameters = self.__device_parameters_repository.get()
        self.__device_parameters_repository.save(replace(device_parameters,
                                                         software_upgrade_post_actions_pending=False))
        self.__notify('Upgrade scripts executed.')

    def __commit_code_current_version(self, new_version_id: str, old_version_id: str):
        self.software_versions_container.set_current_version(new_version_id, old_version_id)

    def __ensure_new_version_is_removed(self, version_id: str):
        app_path = self.software_versions_container.get_path_for_new_version(version_id)
        shutil.rmtree(path=app_path, ignore_errors=True)

    def __notify(self, message: str) -> None:
        socketio_app.emit('action', {'type': 'SOFTWARE_UPGRADE_OUTPUT', 'payload': message})
