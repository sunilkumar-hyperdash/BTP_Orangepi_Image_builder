from typing import List, Optional

from domain.fw_version.fw_version import FWVersion
from domain.fw_version.fw_version_repository import \
    FWVersionRepository


class FakeFWVersionRepository(FWVersionRepository):
    def __init__(self, initial_versions_records: List[FWVersion] = None):
        self.versions_records = []
        if initial_versions_records:
            [self._save(record) for record in initial_versions_records]

    def get_last_record(self) -> Optional[FWVersion]:
        if not self.versions_records:
            return None
        else:
            return sorted(
                self.versions_records, key=lambda record: record.created_at
            )[-1]

    def _save(self, record: FWVersion) -> None:
        self.versions_records += [record]
