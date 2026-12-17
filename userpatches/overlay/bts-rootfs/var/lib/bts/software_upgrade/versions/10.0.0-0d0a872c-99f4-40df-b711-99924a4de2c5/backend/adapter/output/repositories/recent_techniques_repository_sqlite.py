import sqlite3
from functools import partial
from sqlite3 import Connection

from flask import json
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.device.operations.recent_techniques.recent_techniques import RecentTechniques
from domain.device.operations.recent_techniques.recent_techniques_repository import RecentTechniquesRepository


class RecentTechniquesRepositorySQLite(RecentTechniquesRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict,):
        self.table_name = 'recent_techniques'
        self.connection: Connection = connection
        sqlite3.register_adapter(RecentTechniques, self.to_json)
        sqlite3.register_converter('RECENT_TECHNIQUES', partial(self.from_json, from_untyped_dict))

    @staticmethod
    def to_json(data: RecentTechniques) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> RecentTechniques:
        return from_untyped_dict(RecentTechniques, json.loads(blob.decode()))

    def get(self) -> RecentTechniques:
        sql_query = f"""
            SELECT body
            FROM {self.table_name} 
        """
        with self.connection as connection:
            result = connection.execute(sql_query).fetchone()
            if result is not None:
                return result[0]
            else:
                return RecentTechniques()

    def save(self, record: RecentTechniques) -> None:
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
