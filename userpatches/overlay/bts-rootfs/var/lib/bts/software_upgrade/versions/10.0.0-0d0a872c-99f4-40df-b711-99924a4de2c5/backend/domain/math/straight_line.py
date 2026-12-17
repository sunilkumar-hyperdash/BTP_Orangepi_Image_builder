from dataclasses import dataclass

@dataclass
class StraightLine:
    scaling_factor: float
    shift: float

    def value_of(self, x: float) -> float:
        return self.scaling_factor * x + self.shift

    @staticmethod
    def from_two_point_reference(raw_low: float,
                                 raw_high: float,
                                 reference_low: float,
                                 reference_high: float):
        scaling_factor = (reference_high - reference_low) / (raw_high - raw_low)
        shift = (0 - raw_low) * scaling_factor + reference_low
        return StraightLine(scaling_factor, shift)
