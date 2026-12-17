from typing import Tuple, List

from injector import inject

from adapter.output.logging.logger import get_logger
from domain.device.status.device_ready_for_operation import DeviceReadyForOperation
from common.cqrs.effects import Effect
from common.reset_to_factory_defaults.domain.reset_to_factory_defaults import ResetToFactoryDefaults
from common.reset_to_factory_defaults.domain.reseter_to_factory_defaults import ReseterToFactoryDefaults
from common.reset_to_factory_defaults.domain.system_reset_to_factory_defaults import SystemResetToFactoryDefaults

logger = get_logger(__name__)


class FakeReseterToFactoryDefaults(ReseterToFactoryDefaults):
    @inject
    def __init__(self):
        pass

    def execute(self, command: ResetToFactoryDefaults) -> Tuple[None, List[Effect]]:
        return None, [SystemResetToFactoryDefaults()]
