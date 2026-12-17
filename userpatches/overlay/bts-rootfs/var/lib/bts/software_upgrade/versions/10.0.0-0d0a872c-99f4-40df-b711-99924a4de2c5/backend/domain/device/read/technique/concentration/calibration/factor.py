from dataclasses import dataclass, field, InitVar
from decimal import Decimal
from typing import List


@dataclass(frozen=True)
class Factor:
    value: float = field(init=False)
    _provided_value: InitVar[float] = 0.0

    def __post_init__(self, _provided_value):
        object.__setattr__(self, 'value', float(Decimal(_provided_value).quantize(Decimal('1.00000'))))

    def serialize(self) -> float:
        return self.value

    def __sub__(self, other):
        return Factor(self.value - other.value)


@dataclass(frozen=True)
class FactorRange:
    lower_limit: Factor
    upper_limit: Factor

    def covers(self, factors: List[Factor]) -> bool:
        if factors is None or len(factors) != 1:
            return True
        return self.lower_limit.value <= factors[0].value <= self.upper_limit.value
