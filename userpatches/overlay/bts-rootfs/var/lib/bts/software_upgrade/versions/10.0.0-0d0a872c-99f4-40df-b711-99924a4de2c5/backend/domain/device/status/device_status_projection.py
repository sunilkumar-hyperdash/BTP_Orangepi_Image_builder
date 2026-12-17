from injector import inject
from polypie import polymorphic

from adapter.input.controller.custom_exception import CustomException
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.cqrs.error.messages.device_messages import DeviceMessages
from common.cqrs.event_bus.domain.projection import Projection
from domain.device.status.device_issue import ProblemWithTemperatureSubsystem, DeviceIssue, HardwareError00301, \
    HardwareError00302, HardwareError00303
from domain.device.status.device_not_ready_for_operation import DeviceNotReadyForOperation
from domain.device.status.device_ready_for_operation import DeviceReadyForOperation
from domain.device.status.device_status import DeviceStatus
from domain.device.status.device_status_repository import DeviceStatusRepository
from domain.device.status.hardware_error_report import HardwareErrorReport
from domain.device.status.hardware_issue_detected import HardwareIssueDetected
from domain.device.temperature.events.system_temperature_setting_timeout import SystemTemperatureSettingTimeout


class DeviceStatusProjection(Projection):
    @inject
    def __init__(self, repository: DeviceStatusRepository):
        self.__repository = repository

    @polymorphic
    def handle(self, event: DeviceReadyForOperation):
        self.__repository.save(DeviceStatus(ready=True, issues=[]))

    @polymorphic
    def handle(self, event: HardwareIssueDetected):
        status = self.__repository.get()
        issues = [*filter(lambda x: type(x) != HardwareIssueDetected, status.issues), *event.issues]
        self.__repository.save(DeviceStatus(ready=False, issues=issues))
        return [DeviceNotReadyForOperation(issues=issues)]

    @polymorphic
    def handle(self, event: SystemTemperatureSettingTimeout):
        status = self.__repository.get()
        issues = [*filter(lambda x: type(x) != ProblemWithTemperatureSubsystem, status.issues),
                  ProblemWithTemperatureSubsystem()]
        self.__repository.save(DeviceStatus(ready=False, issues=issues))
        return [DeviceNotReadyForOperation(issues=issues)]

    @polymorphic
    def handle(self, event: HardwareErrorReport):
        status = self.__repository.get()
        issue = self.__get_hardware_error_issue(event)
        if self.__check_if_hardware_error_already_exists(status, issue):
            return
        issues = [*filter(lambda x: type(x) != HardwareErrorReport, status.issues),
                  issue]
        self.__repository.save(DeviceStatus(ready=False, issues=issues))
        custom_device_message = self.__get_device_message(event)
        raise CustomException(custom_device_message.message,
                              custom_device_message.error_type,
                              custom_device_message.code,
                              custom_device_message.source,
                              custom_device_message.list_value,
                              custom_device_message.critical_error)

    def __check_if_hardware_error_already_exists(self, status: DeviceStatus, issue: DeviceIssue) -> bool:
        return any(isinstance(x, type(issue)) for x in status.issues)

    def __get_hardware_error_issue(self, event: HardwareErrorReport) -> DeviceIssue:
        if event.is_peltier_and_peltier_fan_error():
            return HardwareError00303()
        if event.is_heater_error():
            return HardwareError00302()
        return HardwareError00301()

    def __get_device_message(self, event: HardwareErrorReport) -> DeviceMessages:
        if event.is_peltier_and_peltier_fan_error():
            return AppValidationMessages.device().peltier_and_peltier_fan_error()
        if event.is_heater_error():
            return AppValidationMessages.device().heater_error()
        return AppValidationMessages.device().peltier_fan_error()
