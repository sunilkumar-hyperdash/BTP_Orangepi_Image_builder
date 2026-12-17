from dataclasses import dataclass, field
from enum import Enum

from injector import inject
from polypie import polymorphic

from domain.device.operations.wash.commands import Wash
from domain.device.operations.wash.events import WashingStarted, WashingDone
from domain.device.parameters.device_parameters_provider import DeviceParametersProvider
from domain.device.read.technique.sum_placing.pumping_done import PumpingDone
from domain.device.read.technique.sum_placing.sip import Sip
from domain.device.settings.settings_repository import DeviceSettingsRepository


class WashProcessStages(Enum):
    FREE = 'FREE'
    WASHING = 'WASHING'


@dataclass
class WashProcessState:
    stage: WashProcessStages = field(default=WashProcessStages.FREE)


class WashProcess:
    @inject
    def __init__(self, device_parameters: DeviceParametersProvider, device_settings: DeviceSettingsRepository):
        self.device_settings = device_settings
        self.device_parameters = device_parameters

    @polymorphic
    def handle(self, state: WashProcessState, effect: Wash):
        if state.stage == WashProcessStages.FREE:
            parameters = self.device_parameters.provide()
            settings = self.device_settings.get()
            steps = int((settings.wash_volume / 10) * parameters.steps_by_10_ul)
            speed = parameters.washing_speed
            return WashProcessState(stage=WashProcessStages.WASHING), [Sip(steps=steps, speed=speed), WashingStarted()]
        else:
            return state, []

    @polymorphic
    def handle(self, state: WashProcessState, effect: PumpingDone):
        if state.stage == WashProcessStages.WASHING:
            return WashProcessState(stage=WashProcessStages.FREE), [WashingDone()]
        else:
            return state, []
