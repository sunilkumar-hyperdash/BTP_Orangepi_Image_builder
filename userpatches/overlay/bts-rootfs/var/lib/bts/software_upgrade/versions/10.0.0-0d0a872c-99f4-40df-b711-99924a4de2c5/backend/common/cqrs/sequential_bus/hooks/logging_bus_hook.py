from dataclasses import replace
from typing import Optional, Union, List

from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from common.cqrs.sequential_bus.sequential_bus_hook import SequentialBusHook
from common.time.clock.infrastructure.monotonic_clock import MonotonicClock
from domain.application.context_error_reporting.create_context_error_report import CreateContextErrorReport
from domain.device.system.file_system.write_file import WriteFile
from domain.unit_types import Second

logger = get_logger(__name__)


class LoggingBusHook(SequentialBusHook):
    @inject
    def __init__(self, monotonic_clock: MonotonicClock):
        self.__clock = monotonic_clock
        self.__start_processing_time: Second = 0

    def begin_processing(self, effect: Effect):
        self.__start_processing_time = self.__clock.now()

    def after_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    def before_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    def end_processing(self, effect: Effect):
        processing_time = f'{"{:.2f}".format(self.__clock.now() - self.__start_processing_time)} s'
        if isinstance(effect, WriteFile):
            logger.debug("%s %s...", replace(effect, content=effect.content[:50]), processing_time)
        elif isinstance(effect, CreateContextErrorReport):
            logger.debug("%s %s...", replace(effect, state=effect.state[:50]), processing_time)
        else:
            logger.debug("%s %s", effect, processing_time)

    def on_push(self, effect: Union[Effect, List[Effect]]):
        pass
