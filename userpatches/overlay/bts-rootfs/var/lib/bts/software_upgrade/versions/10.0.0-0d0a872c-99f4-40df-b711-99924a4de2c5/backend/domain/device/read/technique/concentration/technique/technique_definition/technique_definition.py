from dataclasses import dataclass, field
from typing import Optional, List, Dict

from domain.device.cuvette_type import CuvetteType
from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.read.technique.concentration.calibration.factor import Factor, FactorRange
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition_carryover import \
    TechniqueDefinitionCarryover
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId, \
    EnabledDisabledTypes, CalibrationTypes, \
    MeasureTypes, QualityControlPoint, ReadingMode, CalibrationPoint, ReactionTypes, Seconds, Nanometers
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.measure.absorbance.absorbance import Absorbance


@dataclass(frozen=True)
class TechniqueDefinition:
    id: TechniqueId
    blank: EnabledDisabledTypes
    calibration: CalibrationTypes
    detection_limit: float
    linearity_limit: float
    measure_type: MeasureTypes
    name: str
    reading_wavelength: Nanometers
    reaction_type: ReactionTypes
    stabilization_time: Seconds
    sample_units: str
    sample_volume: int
    temperature: Temperature
    normal_maximum_value: Optional[float]
    normal_minimum_value: Optional[float]
    blank_upper_limit: Optional[Absorbance] = field(default=None)
    constant: Optional[float] = field(default=None)
    reading_time: Optional[Seconds] = field(default=None)
    reference_reading_wavelength: Optional[Nanometers] = field(default=None)
    decimal_positions: int = field(default=3)
    incubation_time: Seconds = field(default=0)
    initial_absorbance: Optional[Absorbance] = field(default=None)
    dilution_factor: Optional[Factor] = field(default=None)
    adjustment_factor: Optional[Factor] = field(default=None)
    adjustment_constant: Optional[float] = field(default=None)
    cuvette_type: CuvetteType = field(default=CuvetteType.FLOW_CELL)
    volume_correction_factor: Optional[Factor] = field(default=None)
    # TODO: remove? Probably belong in TechniqueParameters instead
    factor: Optional[Factor] = field(default=None)
    factor_range: Optional[FactorRange] = field(default=None)
    quality_control_definition: List[QualityControlPoint] = field(
        default_factory=lambda: [QualityControlPoint(quality_control_level=1),
                                 QualityControlPoint(quality_control_level=2),
                                 QualityControlPoint(quality_control_level=3)])
    reading_mode: ReadingMode = field(default=ReadingMode.MONOCHROMATIC)
    standard_calibration_points: List[CalibrationPoint] = field(default_factory=lambda: [
        CalibrationPoint(number=1),
        CalibrationPoint(number=2),
        CalibrationPoint(number=3),
        CalibrationPoint(number=4),
        CalibrationPoint(number=5),
    ])
    cuvette_carryover: Dict[FlowCellCuvette, TechniqueDefinitionCarryover] = field(default_factory=dict)
    deleted: bool = field(default=False)

    def enabled_standard_calibration_points(self) -> List[CalibrationPoint]:
        return list(filter(lambda x: x.enabled == EnabledDisabledTypes.ENABLED, self.standard_calibration_points))