from typing import Optional, Dict, List, Tuple

from common.cqrs.sagas.saga_states_repository import SagaStatesRepository, SagaId, SagaType, SagaState


class SagaStatesRepositoryInMemory(SagaStatesRepository):

    def __init__(self):
        self.__states: Dict[SagaType, SagaState] = {}

    def save(self, saga_type: SagaType, state: SagaState) -> None:
        self.__states[saga_type] = state

    def state(self, saga_type: SagaType) -> Optional[SagaState]:
        return self.__states.get(saga_type)

    def state_ids(self, saga_type: SagaType) -> List[SagaId]:
        return [saga_id for saga_id, _state_type in self.__states.keys() if _state_type == saga_type]

    def remove(self, saga_type: SagaType) -> None:
        self.__states.pop(saga_type)

    def all(self) -> Dict[Tuple[SagaId, SagaType], SagaState]:
        return self.__states
