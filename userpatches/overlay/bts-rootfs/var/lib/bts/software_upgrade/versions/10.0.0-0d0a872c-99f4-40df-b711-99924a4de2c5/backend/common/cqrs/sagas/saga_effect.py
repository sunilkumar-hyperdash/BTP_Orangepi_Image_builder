from abc import ABC

from common.cqrs.effects import Effect


class SagaEffect(Effect, ABC):
    pass
