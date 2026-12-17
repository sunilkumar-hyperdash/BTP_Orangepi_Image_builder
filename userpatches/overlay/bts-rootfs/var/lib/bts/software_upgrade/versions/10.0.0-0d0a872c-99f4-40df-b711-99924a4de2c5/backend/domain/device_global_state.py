from injector import singleton


@singleton
class DeviceGlobalState:
    __upgrading_in_process: bool = False

    def __init__(self):
        self._set_initial_global_state()

    # region Initialization
    def _set_initial_global_state(self):
        self.__upgrading_in_process = False
    # endregion

    def set_upgrading_in_process(self, upgrading: bool):
        self.__upgrading_in_process = upgrading

    def is_upgrading_in_process(self) -> bool:
        return self.__upgrading_in_process