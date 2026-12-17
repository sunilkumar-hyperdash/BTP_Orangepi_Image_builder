import sqlite3
from functools import partial
from sqlite3 import Connection
from typing import Optional

from flask import json
from injector import inject

from apps.api.app.tools import FromUntypedDict
from adapter.output.ascustomdict import ascustomdict
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters_repository import \
    TechniqueParametersRepository


class TechniqueParametersRepositorySQLite(TechniqueParametersRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict,):
        self.table_name = 'technique_parameters'
        self.connection: Connection = connection
        sqlite3.register_adapter(TechniqueParameters, self.to_json)
        sqlite3.register_converter('TECHNIQUE_PARAMETERS', partial(self.from_json, from_untyped_dict))

    @staticmethod
    def to_json(data: TechniqueParameters) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> TechniqueParameters:
        return from_untyped_dict(TechniqueParameters, json.loads(blob.decode()))

    def by_id(self, technique_id: TechniqueId) -> TechniqueParameters:
        sql_query = f"SELECT body FROM {self.table_name} WHERE technique_id=?"
        with self.connection as connection:
            results = connection.execute(sql_query, (technique_id.contents.__str__(),)).fetchone()
            if results and len(results) == 1:
                return results[0]
            else:
                raise ValueError

    def save(self, technique: TechniqueParameters) -> None:
        sql_query = f"INSERT INTO {self.table_name} (technique_id, body) VALUES (?, ?) " \
                    f"ON CONFLICT(technique_id) DO UPDATE SET body=excluded.body;"
        with self.connection as connection:
            connection.execute(sql_query, (
                technique.technique_id.serialize(),
                technique,
            ))

    def exists(self, technique_id: TechniqueId) -> bool:
        sql_query = f"SELECT EXISTS(SELECT 1 FROM {self.table_name} WHERE technique_id='{technique_id.serialize()}');"
        with self.connection as connection:
            result = connection.execute(sql_query)
            return result.fetchone()[0] == 1

    def search_by_id(self, technique_id: TechniqueId) -> Optional[TechniqueParameters]:
        sql_query = f"SELECT body FROM {self.table_name} WHERE technique_id=?"
        with self.connection as connection:
            results = connection.execute(sql_query, (technique_id.contents.__str__(),)).fetchone()
            if results and len(results) == 1:
                return results[0]
            else:
                return None
