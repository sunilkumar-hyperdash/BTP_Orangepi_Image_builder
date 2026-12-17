import json
from typing import List, Tuple, Union, Type

from injector import inject
from polypie import polymorphic

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import from_javascript, FromUntypedDict
from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.actuators.actuator import Actuator
from common.cqrs.effects import Effect
from common.http.http_client import HttpClient
from domain.cloud.cloud_effects import CloudQuery, CloudCommand
from domain.cloud.cloud_request_failed import CloudRequestFailed
from domain.cloud.upload.request_upload_access import RequestUploadAccess
from domain.cloud.upload.upload_file import UploadFile, FileUploaded, UploadFileFailed

CloudEffect: Type[Union[CloudCommand, CloudQuery]] = Union[RequestUploadAccess]


class CloudActuator(Actuator):

    @inject
    def __init__(self, config: PhotometerConfig, from_untyped_dict: FromUntypedDict, http_client: HttpClient):
        self.__cloud_api_endpoint = config.cloud_api_url
        self.__from_untyped_dict = from_untyped_dict
        self.__http_client = http_client

    @polymorphic
    def execute(self, effect: CloudEffect) -> Tuple[None, List[Effect]]:
        body_as_dict = ascustomdict(effect)
        body_for_cloud_as_dict = {
            "type": body_as_dict["type"],
            "payload": {key: value for key, value in body_as_dict.items() if key != "type"}
        }
        try:
            response = self.__http_client.post(self.__cloud_api_endpoint, body=body_for_cloud_as_dict)
        except Exception as err:
            return None, [CloudRequestFailed(effect.operation_id, error_message=str(err))]
        response_as_dict = from_javascript(json.loads(response.text))
        if response.ok:
            if isinstance(effect, CloudQuery):
                # TODO: add support for Python 3.7
                response_type = type(effect).__orig_bases__[0].__args__[0]
                typed_response = self.__from_untyped_dict(response_type, response_as_dict)
                return None, [typed_response]
            else:
                return None, []
        else:
            cloud_request_failed = self.__from_untyped_dict(CloudRequestFailed, {
                "operation_id": effect.operation_id.serialize(),
                **response_as_dict
            })
            return None, [cloud_request_failed]

    @polymorphic
    def execute(self, effect: UploadFile) -> Tuple[None, List[Effect]]:
        try:
            response = self.__http_client.upload(effect.url, from_path=effect.source_path)
        except Exception as err:
            return None, [UploadFileFailed(effect.operation_id, error_message=str(err))]
        if response.ok:
            return None, [FileUploaded(effect.operation_id)]
        else:
            return None, [UploadFileFailed(effect.operation_id, error_message=response.text)]
