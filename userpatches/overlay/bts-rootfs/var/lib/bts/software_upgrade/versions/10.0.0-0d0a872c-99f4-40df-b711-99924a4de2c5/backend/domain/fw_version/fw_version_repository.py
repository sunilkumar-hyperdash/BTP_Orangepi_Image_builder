import abc

from typing import Optional, Callable


from domain.fw_version.fw_version import FWVersion


class FWVersionRepository(abc.ABC):
    @abc.abstractmethod
    def _save(self, record: FWVersion) -> None:
        pass

    @abc.abstractmethod
    def get_last_record(self) -> Optional[FWVersion]:
        pass

    def save_if_condition(self, new_record: FWVersion, condition: Callable,
                          condition_args: list) -> None:
        if condition(*condition_args):
            self._save(new_record)
