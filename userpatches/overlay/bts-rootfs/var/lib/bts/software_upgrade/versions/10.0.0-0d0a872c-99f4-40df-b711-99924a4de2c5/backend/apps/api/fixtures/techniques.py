from domain.device.read.technique.concentration.calibration.factor import Factor
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import EnabledDisabledTypes, \
    CalibrationTypes, MeasureTypes, \
    TechniqueId, CalibrationPoint, ReadingMode, ReactionTypes
from domain.device.read.technique.sum_placing.temperature.temperature import Temperature
from domain.measure.absorbance.absorbance import Absorbance


def standard_endpoint_technique(an_id: TechniqueId, name: str) -> TechniqueDefinition:
    return TechniqueDefinition(id=an_id,
                               blank=EnabledDisabledTypes.ENABLED,
                               blank_upper_limit=0.150,
                               calibration=CalibrationTypes.FACTOR,
                               constant=None,
                               decimal_positions=3,
                               detection_limit=0,
                               dilution_factor=Factor(1),
                               incubation_time=0,
                               initial_absorbance=Absorbance(0),
                               linearity_limit=20,
                               measure_type=MeasureTypes.END_POINT,
                               name=name,
                               normal_maximum_value=1.1,
                               normal_minimum_value=0.6,
                               quality_control_definition=[],
                               reaction_type=ReactionTypes.INCREASING,
                               reading_time=3,
                               reading_mode=ReadingMode.MONOCHROMATIC,
                               reading_wavelength=505,
                               reference_reading_wavelength=None,
                               stabilization_time=5,
                               standard_calibration_points=[CalibrationPoint(enabled=EnabledDisabledTypes.DISABLED,
                                                                             number=1,
                                                                             ),
                                                            CalibrationPoint(enabled=EnabledDisabledTypes.DISABLED,
                                                                             number=2,
                                                                             ),
                                                            CalibrationPoint(enabled=EnabledDisabledTypes.DISABLED,
                                                                             number=3,
                                                                             ),
                                                            CalibrationPoint(enabled=EnabledDisabledTypes.DISABLED,
                                                                             number=4,
                                                                             ),
                                                            CalibrationPoint(enabled=EnabledDisabledTypes.DISABLED,
                                                                             number=5,
                                                                             ),
                                                            ],
                               sample_units='mg/dL',
                               sample_volume=400,
                               temperature=Temperature(25),
                               factor=Factor(300.0))

LEDDefinitions = [
    {
        'id': 'd33d6832-6043-4122-80a8-2bbf8edbe399',
        'wavelength': 340,
        'hardwareId': 0
    },
    {
        'id': 'df1957b5-d188-497a-ada8-31b46c549cbb',
        'wavelength': 405,
        'hardwareId': 1
    },
    {
        'id': 'd0c5ee21-0437-45c9-afd9-b023b5fab136',
        'wavelength': 505,
        'hardwareId': 2
    },
    {
        'id': '071e22cb-26e8-431a-8677-de6d57461f93',
        'wavelength': 535,
        'hardwareId': 3
    },
    {
        'id': 'ade5897a-2497-4552-b397-cfe204006e67',
        'wavelength': 560,
        'hardwareId': 4
    },
    {
        'id': 'a75bbf7c-39b7-43f8-86ca-00554d4f3b05',
        'wavelength': 600,
        'hardwareId': 5
    },
    {
        'id': 'd9169f15-0e6e-467c-b3e4-1938de202b31',
        'wavelength': 635,
        'hardwareId': 6
    },
    {
        'id': '370e62d6-ad21-41c3-9934-d50c2813621a',
        'wavelength': 670,
        'hardwareId': 7
    },
]
