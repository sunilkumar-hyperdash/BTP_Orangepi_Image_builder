import sqlite3
from functools import partial
from sqlite3 import Connection
from typing import List

from flask import json
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId


class TechniqueDefinitionsRepositorySQLite(TechniqueDefinitionsRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict):
        self.table_name = 'technique_definition'
        self.connection: Connection = connection
        sqlite3.register_adapter(TechniqueDefinition, self.to_json)
        sqlite3.register_converter('TECHNIQUE_DEFINITION', partial(self.from_json,from_untyped_dict))

    @staticmethod
    def to_json(data: TechniqueDefinition) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> TechniqueDefinition:
        return from_untyped_dict(TechniqueDefinition, json.loads(blob.decode()))

    def by_id(self, technique_id: TechniqueId) -> TechniqueDefinition:
        sql_query = f"SELECT body FROM {self.table_name} WHERE id=?"
        with self.connection as connection:
            results = connection.execute(sql_query, (technique_id.contents.__str__(),)).fetchone()
            if results and len(results) == 1:
                return results[0]
            else:
                raise ValueError

    def all(self) -> List[TechniqueDefinition]:
        sql_query = f"SELECT body FROM {self.table_name}"
        with self.connection as connection:
            return [row[0] for row in connection.execute(sql_query).fetchall()]

    def save(self, technique: TechniqueDefinition) -> None:
        sql_query = f"INSERT INTO {self.table_name} (id, body) VALUES (?, ?) " \
                    f"ON CONFLICT(id) DO UPDATE SET body=excluded.body;"
        with self.connection as connection:
            connection.execute(sql_query, (
                technique.id.contents.__str__(),
                technique,
            ))

    def exists(self, technique_id: TechniqueId) -> bool:
        sql_query = f"SELECT EXISTS(SELECT 1 FROM {self.table_name} WHERE id='{technique_id.serialize()}');"
        with self.connection as connection:
            result = connection.execute(sql_query)
            return result.fetchone()[0] == 1
