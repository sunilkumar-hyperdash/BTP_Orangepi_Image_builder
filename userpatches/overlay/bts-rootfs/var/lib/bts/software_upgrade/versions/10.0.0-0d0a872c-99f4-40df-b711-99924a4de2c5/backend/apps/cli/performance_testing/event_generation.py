from datetime import datetime, timedelta
from random import randint, choice
from typing import List

from common.cqrs.effects import Event
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.blank.concentration_blank_measured import ConcentrationBlankMeasured
from domain.device.read.technique.concentration.calibration.concentration_calibration_measured import \
    ConcentrationCalibrationMeasured
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.sample.concentration_sample_measured import ConcentrationSampleMeasured
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.absorbance.absorbance import Absorbance
from domain.measure.concentration.quality_control.quality_control_measured import QualityControlMeasured
from domain.reading.led_reading_parameters import LedReadingParameters
from domain.reading.mono_chromatic_light_reading import MonoChromaticLightReading
from domain.reading.mono_dark_reading import MonoDarkReading


def generate_fake_events(available_technique_ids: List[TechniqueId], when: datetime) -> List[Event]:
    return [
        ConcentrationBlankMeasured(
            absorbance=Absorbance(1),
            occurred_at=random_date(when),
            procedure_id=ProcedureId(),
            replicas=[],
            valid=False,
            technique_id=choice(available_technique_ids),
            baseline_reading=MonoChromaticLightReading(0, 0, LedReadingParameters(0, 0, 0)),
            dark_reading=MonoDarkReading(0, 0, 0),
            operator_id=None
        ),
        ConcentrationCalibrationMeasured(
            absorbance=Absorbance(),
            baseline_reading=MonoChromaticLightReading(0, 0, LedReadingParameters(0, 0, 0)),
            calibration_point=0,
            concentration=Concentration(),
            completed=False,
            dark_reading=MonoDarkReading(0, 0, 0),
            occurred_at=random_date(when),
            procedure_id=ProcedureId(),
            replicas=[],
            sample_units="",
            standard_calibration_set=[],
            standard_factors=[],
            technique_id=choice(available_technique_ids),
            valid=False,
            calibration_errors=[],
            operator_id=None
        ),
        ConcentrationSampleMeasured(
            absorbance=Absorbance(),
            concentration=Concentration(),
            normal=False,
            procedure_id=ProcedureId(),
            occurred_at=random_date(when),
            replicas=[],
            sample_units="",
            technique_id=choice(available_technique_ids),
            valid=False,
            baseline_reading=MonoChromaticLightReading(0, 0, LedReadingParameters(0, 0, 0)),
            dark_reading=MonoDarkReading(0, 0, 0),
            sample_id=None,
            operator_id=None
        ),
        QualityControlMeasured(
            concentration=Concentration(),
            sigma=0.0,
            absorbance=Absorbance(),
            compliant=False,
            occurred_at=random_date(when),
            procedure_id=ProcedureId(),
            quality_control_level=0,
            sample_units="",
            success_lower_limit=Concentration(),
            success_upper_limit=Concentration(),
            success_average=Concentration(),
            technique_id=choice(available_technique_ids),
            baseline_reading=MonoChromaticLightReading(0, 0, LedReadingParameters(0, 0, 0)),
            dark_reading=MonoDarkReading(0, 0, 0),
            quality_control_lot=None,
            readings=[],
            operator_id=None
        )
    ]


def random_date(a_date: datetime) -> datetime:
    start = a_date.replace(minute=0, hour=0, second=0)
    end = a_date.replace(minute=59, hour=23, second=59)
    return start + timedelta(seconds=randint(0, int((end - start).total_seconds())))
