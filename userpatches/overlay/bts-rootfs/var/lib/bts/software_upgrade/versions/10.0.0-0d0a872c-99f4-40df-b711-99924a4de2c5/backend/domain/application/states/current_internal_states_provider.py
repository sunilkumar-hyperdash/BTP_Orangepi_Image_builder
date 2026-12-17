from typing import Tuple, Dict, List

from injector import inject

from adapter.output.ascustomdict import ascustomdict
from common.cqrs.sagas.saga_states_repository import SagaStatesRepository, SagaType, SagaState

_FlattenedState = Tuple[SagaType, SagaState]


class CurrentInternalStatesProvider:

    @inject
    def __init__(self, repository: SagaStatesRepository):
        self.__repository = repository

    def get_current_internal_state(self) -> dict:
        return self.__saga_states()

    def __saga_states(self):
        states: Dict[SagaType, SagaState] = self.__repository.all()
        return {
            type_.__name__: [
                {
                    'type': state.__class__.__name__,
                    'state': ascustomdict(state) if state is not None else None
                }
            ]
            for type_, state in states.items()
        }
