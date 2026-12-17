from typing import Tuple, List

from injector import inject
from polypie import polymorphic

from adapter.internal.device.client.device_client import DeviceClient
from common.cqrs.actuators.actuator import Actuator
from common.cqrs.effects import Effect
from domain.device.read.device.beep import Beep


class BuzzerActuator(Actuator):
    @inject
    def __init__(self,
                 client: DeviceClient):
        self.client = client

    @polymorphic
    def execute(self, command: Beep) -> Tuple[None, List[Effect]]:
        self.client.beep()
        return None, []
