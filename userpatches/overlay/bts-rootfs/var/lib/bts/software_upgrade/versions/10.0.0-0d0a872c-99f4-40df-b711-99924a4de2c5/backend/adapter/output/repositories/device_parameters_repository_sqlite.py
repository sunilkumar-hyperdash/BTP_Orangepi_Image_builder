import sqlite3
from functools import partial
from sqlite3 import Connection

from flask import json
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.device.parameters.device_parameters import DeviceParameters
from domain.device.parameters.parameters_repository import DeviceParametersRepository


class DeviceParametersRepositorySQLite(DeviceParametersRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict):
        self.table_name = 'device_parameters'
        self.connection: Connection = connection
        sqlite3.register_adapter(DeviceParameters, self.to_json)
        sqlite3.register_converter('DEVICE_PARAMETERS', partial(self.from_json, from_untyped_dict))

    @staticmethod
    def to_json(data: DeviceParameters) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> DeviceParameters:
        return from_untyped_dict(DeviceParameters, json.loads(blob.decode()))

    def get(self) -> DeviceParameters:
        sql_query = f"""
            SELECT body
            FROM {self.table_name} 
        """
        with self.connection as connection:
            result = connection.execute(sql_query).fetchone()
            return result[0]

    def save(self, record: DeviceParameters) -> None:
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
