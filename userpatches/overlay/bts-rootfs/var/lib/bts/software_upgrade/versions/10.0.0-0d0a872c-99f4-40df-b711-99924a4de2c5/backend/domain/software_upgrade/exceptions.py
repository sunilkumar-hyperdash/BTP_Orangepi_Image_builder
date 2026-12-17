class SoftwareUpgradeError(Exception):
    pass


class UpgradeError(SoftwareUpgradeError):
    pass


class FileHashError(SoftwareUpgradeError):
    pass
