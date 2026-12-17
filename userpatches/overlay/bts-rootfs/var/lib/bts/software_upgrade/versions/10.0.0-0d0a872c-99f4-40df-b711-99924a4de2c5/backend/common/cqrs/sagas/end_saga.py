from dataclasses import dataclass

from common.cqrs.sagas.saga_effect import SagaEffect


@dataclass(frozen=True)
class EndSaga(SagaEffect):
    pass
