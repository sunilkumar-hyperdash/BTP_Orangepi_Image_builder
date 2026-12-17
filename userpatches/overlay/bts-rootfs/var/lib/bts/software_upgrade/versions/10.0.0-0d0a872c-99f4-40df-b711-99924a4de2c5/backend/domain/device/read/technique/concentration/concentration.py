import statistics
from dataclasses import dataclass, field, InitVar
from decimal import Decimal

from adapter.output.logging.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True)
class Concentration:
    value: float = field(init=False)
    _provided_value: InitVar[float] = 0.0

    def __post_init__(self, _provided_value):
        try:
            object.__setattr__(self, 'value', float(Decimal(_provided_value).quantize(Decimal('1.0000'))))
        except Exception as err:
            logger.error(f'Could not convert {_provided_value} to Concentration')
            raise err

    def serialize(self) -> float:
        return self.value

    def __sub__(self, other):
        return Concentration(self.value - other.value)


def sigma(lower_limit: Concentration, upper_limit: Concentration, sample: Concentration):
    limit_average = average(lower_limit, upper_limit)
    one_sigma = (upper_limit.value - limit_average.value) / 3
    sigma = (sample.value - limit_average.value) / one_sigma
    return sigma


def average(lower_limit: Concentration, upper_limit: Concentration) -> Concentration:
    return Concentration(statistics.mean([upper_limit.value, lower_limit.value]))
