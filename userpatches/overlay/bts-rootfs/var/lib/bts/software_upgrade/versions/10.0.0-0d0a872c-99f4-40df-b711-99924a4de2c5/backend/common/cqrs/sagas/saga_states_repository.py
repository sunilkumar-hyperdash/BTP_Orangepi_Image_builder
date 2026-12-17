import abc
from typing import TypeVar, Optional, Any, List, Dict, Tuple

SagaId = Any
SagaState = TypeVar("SagaState")
SagaType = TypeVar("SagaType")


class SagaStatesRepository(abc.ABC):
    @abc.abstractmethod
    def save(self, saga_type: SagaType, state: SagaState) -> None:
        pass

    @abc.abstractmethod
    def state(self, saga_type: SagaType) -> Optional[SagaState]:
        pass

    @abc.abstractmethod
    def state_ids(self, saga_type: SagaType) -> List[SagaId]:
        pass

    @abc.abstractmethod
    def remove(self, saga_type: SagaType) -> None:
        pass

    @abc.abstractmethod
    def all(self) -> Dict[Tuple[SagaId, SagaType], SagaState]:
        pass
