from typing import Dict

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.cqrs.query_bus.domain.query_handler import QueryHandler
from common.effect_store.effect_store import EffectStore
from common.effect_store.fetch_stored_effects import GetStoredEffects


class EffectStoreFetcher(QueryHandler):
    @inject
    def __init__(self, store: EffectStore):
        self.__store = store

    def execute(self, query: GetStoredEffects) -> Dict:
        return {
            'operation_id': query.operation_id.serialize(),
            'effects': [ascustomdict(effect) for effect in list(self.__store)]
        }
