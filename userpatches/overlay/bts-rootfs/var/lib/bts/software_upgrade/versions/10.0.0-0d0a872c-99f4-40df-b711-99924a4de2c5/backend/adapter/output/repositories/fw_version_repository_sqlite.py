from sqlite3 import Connection

from flask import json
from injector import inject
from typing import Optional

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.fw_version.fw_version_repository import \
    FWVersionRepository
from domain.fw_version.fw_version import FWVersion


class FWVersionRepositorySQLite(FWVersionRepository):
    table_name = 'firmware_version'
    primary_id = 'id'
    fw_version_column = 'firmware_version'
    created_at_column = 'created_at'

    @inject
    def __init__(self, connection: Connection,
                 from_untyped_dict: FromUntypedDict,):
        self.connection: Connection = connection

    @staticmethod
    def to_json(data: FWVersion) -> bytes:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> FWVersion:
        return from_untyped_dict(FWVersion, json.loads(blob.decode()))

    def get_last_record(self) -> Optional[FWVersion]:
        sql_query = f"""
            SELECT "{self.fw_version_column}", "{self.created_at_column}" FROM 
            {self.table_name} ORDER BY {self.primary_id} DESC LIMIT 1;
        """
        with self.connection as connection:
            result = connection.execute(sql_query).fetchone()
            if result is not None:
                return FWVersion(*result)
            else:
                return None

    def _save(self, record: FWVersion) -> None:
        sql_query = f"""
            INSERT INTO {self.table_name} ({self.fw_version_column}) VALUES (?)
        """
        with self.connection as connection:
            connection.execute(sql_query, (record.version, ))
