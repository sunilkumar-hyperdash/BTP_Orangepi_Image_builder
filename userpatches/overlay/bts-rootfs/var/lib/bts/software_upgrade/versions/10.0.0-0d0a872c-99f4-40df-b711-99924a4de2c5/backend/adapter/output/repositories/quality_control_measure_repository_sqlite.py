import sqlite3
from datetime import datetime
from functools import partial
from sqlite3 import Connection
from typing import List

from flask import json
from injector import inject

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.tools import FromUntypedDict
from domain.device.read.procedure_id import ProcedureId
from domain.device.read.technique.concentration.technique.technique_definition.exceptions import \
    UnknownQualityControlMeasure
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure
from domain.measure.concentration.quality_control.quality_control_measure_repository import \
    QualityControlMeasureRepository


class QualityControlMeasureRepositorySQLite(QualityControlMeasureRepository):
    @inject
    def __init__(self, connection: Connection, from_untyped_dict: FromUntypedDict):
        self.table_name = 'quality_control'
        self.connection: Connection = connection
        sqlite3.register_adapter(QualityControlMeasure, self.to_json)
        sqlite3.register_converter('QUALITY_CONTROL_MEASURE', partial(self.from_json, from_untyped_dict))

    @staticmethod
    def to_json(data: QualityControlMeasure) -> str:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(from_untyped_dict: FromUntypedDict, blob) -> QualityControlMeasure:
        return from_untyped_dict(QualityControlMeasure, json.loads(blob.decode()))

    def search_by_technique_id_and_period(self, technique_id: TechniqueId,
                                          from_date: datetime, to_date: datetime) -> List[QualityControlMeasure]:
        sql_query = f"""
            SELECT body 
            FROM {self.table_name} 
            WHERE technique_id = ? AND occurred_at >= datetime(?) AND occurred_at <= datetime(?)
        """
        with self.connection as connection:
            return [row[0] for row in connection.execute(sql_query, (
                technique_id.serialize(),
                from_date,
                to_date
            )).fetchall()]

    def by_technique_id_and_period(self, technique_id: TechniqueId,
                                   from_date: datetime, to_date: datetime) -> List[QualityControlMeasure]:
        measures = self.search_by_technique_id_and_period(technique_id, from_date, to_date)
        if not measures:
            raise UnknownQualityControlMeasure(
                'Could not find Quality Control Measure by technique_id {}'.format(technique_id.serialize()))
        return measures

    def search_last_n_by_technique_id(self, technique_id: TechniqueId,
                                      limit: int) -> List[QualityControlMeasure]:
        return self.__search_last_n_by_technique_id_and_level(technique_id, 1, limit) \
               + self.__search_last_n_by_technique_id_and_level(technique_id, 2, limit) \
               + self.__search_last_n_by_technique_id_and_level(technique_id, 3, limit) \
               + self.__search_last_n_by_technique_id_and_level(technique_id, 4, limit) \
               + self.__search_last_n_by_technique_id_and_level(technique_id, 5, limit)

    def save(self, measure: QualityControlMeasure) -> None:
        sql_query = f"""
            INSERT INTO {self.table_name} (procedure_id, technique_id, occurred_at, level, body) VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(technique_id, procedure_id, level) DO UPDATE 
            SET technique_id=excluded.technique_id, occurred_at=excluded.occurred_at, level=excluded.level, body=excluded.body;
        """
        with self.connection as connection:
            connection.execute(sql_query, (
                measure.procedure_id.serialize(),
                measure.technique_id.serialize(),
                measure.occurred_at,
                measure.quality_control_level,
                measure,
            ))

    def __search_last_n_by_technique_id_and_level(self, technique_id: TechniqueId, level: int, limit: int) -> \
            List[QualityControlMeasure]:
        sql_query = f"""
                    SELECT body 
                    FROM {self.table_name} 
                    WHERE technique_id = ? AND level = ?
                    ORDER BY occurred_at DESC
                    LIMIT ?
            """
        with self.connection as connection:
            return [row[0] for row in connection.execute(sql_query, (
                technique_id.serialize(),
                level,
                limit
            )).fetchall()]

    def delete(self, procedure_id: ProcedureId, level: int) -> None:
        sql_query = f"""
            DELETE FROM {self.table_name} WHERE procedure_id = ? AND level = ?;
        """
        with self.connection as connection:
            connection.execute(sql_query, (
                procedure_id.serialize(),
                level
            ))
