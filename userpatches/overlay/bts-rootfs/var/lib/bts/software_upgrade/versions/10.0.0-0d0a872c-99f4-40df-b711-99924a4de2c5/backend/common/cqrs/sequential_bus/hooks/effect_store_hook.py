from typing import Optional, Union, List

from injector import inject

from adapter.output.logging.logger import get_logger
from common.cqrs.effects import Effect
from common.cqrs.sequential_bus.sequential_bus_hook import SequentialBusHook
from common.effect_store.effect_store import EffectStore

logger = get_logger(__name__)


class StoreEffectsHook(SequentialBusHook):
    @inject
    def __init__(self, effect_store: EffectStore):
        self._effect_store = effect_store

    def begin_processing(self, effect: Effect):
        pass

    def after_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    def before_handler(self, effect: Effect, human_friendly_name: Optional[str]):
        pass

    def end_processing(self, effect: Effect):
        pass

    def on_push(self, effect: Union[Effect, List[Effect]]):
        if not isinstance(effect, List):
            effect = [effect]
        for effect_item in effect:
            self._effect_store.append(effect_item)
