from dataclasses import dataclass, field, InitVar
from decimal import Decimal


@dataclass(frozen=True)
class Temperature:
    value: float = field(init=False)
    _provided_value: InitVar[float] = 0.0

    def __post_init__(self, _provided_value):
        object.__setattr__(self, 'value', float(Decimal(_provided_value).quantize(Decimal('1.0'))))

    def serialize(self) -> float:
        return self.value
