import sqlite3
from functools import partial
from sqlite3 import Connection

from flask import json
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.device.settings.device_settings import DeviceSettings
from domain.device.settings.settings_repository import DeviceSettingsRepository


class DeviceSettingsRepositorySQLite(DeviceSettingsRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict):
        self.table_name = 'device_settings'
        self.connection: Connection = connection
        sqlite3.register_adapter(DeviceSettings, self.to_json)
        sqlite3.register_converter('DEVICE_SETTINGS', partial(self.from_json, from_untyped_dict))

    @staticmethod
    def to_json(data: DeviceSettings) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> DeviceSettings:
        return from_untyped_dict(DeviceSettings, json.loads(blob.decode()))

    def get(self) -> DeviceSettings:
        sql_query = f"""
            SELECT body
            FROM {self.table_name} 
        """
        with self.connection as connection:
            result = connection.execute(sql_query).fetchone()
            return DeviceSettings() if result is None else result[0]

    def save(self, record: DeviceSettings) -> None:
        sql_query = f"""
            INSERT INTO {self.table_name} 
            (id, body) VALUES (?, ?)
            ON CONFLICT(id) DO UPDATE 
            SET body=excluded.body;
        """
        with self.connection as connection:
            connection.execute(sql_query, (
                1,
                record,
            ))
