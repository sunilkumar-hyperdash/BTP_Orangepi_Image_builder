from enum import Enum


class ReadingType(Enum):
    ABSORBANCE_BASELINE = 'AbsorbanceBaseline'
    ABSORBANCE_SAMPLE = 'AbsorbanceSample'
    SAMPLE = 'Sample'
    SAMPLE_REPLICA = 'SampleReplica'
    BASELINE = 'ConcentrationBaseline'
    QUALITY_CONTROL = 'QualityControl'
    QUALITY_CONTROL_REPLICA = 'QualityControlReplica'
    BLANK = 'Blank'
    BLANK_REPLICA = 'BlankReplica'
    CALIBRATION = 'Calibration'
    CALIBRATION_REPLICA = 'CalibrationReplica'
    BASELINE_CALIBRATION = 'BaselineCalibration'

    def serialize(self) -> str:
        return self.value
