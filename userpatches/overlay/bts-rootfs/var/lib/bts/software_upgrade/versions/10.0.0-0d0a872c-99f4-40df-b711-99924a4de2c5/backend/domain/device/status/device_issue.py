from common.serialization.serializes_with_type import SerializesWithType


class DeviceIssue:
    pass


class PhotometryBoardNotConnected(DeviceIssue, SerializesWithType):
    pass


class ProblemWithTemperatureSubsystem(DeviceIssue, SerializesWithType):
    pass


class HardwareError00301(DeviceIssue, SerializesWithType):
    pass


class HardwareError00302(DeviceIssue, SerializesWithType):
    pass


class HardwareError00303(DeviceIssue, SerializesWithType):
    pass
