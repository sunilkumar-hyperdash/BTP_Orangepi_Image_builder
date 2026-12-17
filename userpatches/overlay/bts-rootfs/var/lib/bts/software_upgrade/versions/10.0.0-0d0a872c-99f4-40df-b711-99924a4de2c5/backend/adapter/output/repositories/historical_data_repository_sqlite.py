import sqlite3
from datetime import datetime
from functools import reduce, partial
from sqlite3 import Connection
from typing import List, Optional, Dict

from flask import json
from injector import inject

from adapter.input.controller.custom_exception import CustomException
from adapter.output.ascustomdict import ascustomdict
from adapter.output.logging.logger import get_logger
from common.cqrs.error.application_validation_messages import AppValidationMessages
from common.repositories.order_by import OrderBy
from domain.device.read.technique.concentration.sample.sample_id import SampleId
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.read.technique.sum_placing.reading_type import ReadingType
from domain.measure.concentration.historical_data.historical_data_repository import HistoricalDataRepository
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord

logger = get_logger(__name__)


class HistoricalDataRepositorySQLite(HistoricalDataRepository):
    @inject
    def __init__(self, connection: Connection):
        self.table_name = 'historical_record'
        self.connection: Connection = connection
        sqlite3.register_adapter(HistoricalRecord, self.to_json)
        sqlite3.register_converter('HISTORICAL_RECORD', partial(self.from_json))

    @staticmethod
    def to_json(data: HistoricalRecord) -> bytes:
        return (json.dumps(ascustomdict(data))).encode()

    @staticmethod
    def from_json(blob) -> Dict:
        try:
            return json.loads(blob.decode())
        except Exception as err:
            logger.error(f'Could not convert {blob} to historical record. {err}')
            raise err

    def search_by_period(self, from_date: datetime, to_date: datetime) -> List[Dict]:
        sql_query = f"""
            SELECT body 
            FROM {self.table_name} 
            WHERE occurred_at >= datetime(?) AND occurred_at <= datetime(?)
        """
        with self.connection as connection:
            return [row[0] for row in connection.execute(sql_query, (
                from_date,
                to_date
            )).fetchall()]

    def by_record_id(self, record_id: str) -> Dict:
        sql_query = f"SELECT body FROM {self.table_name} WHERE id=?"
        with self.connection as connection:
            results = connection.execute(sql_query, (record_id,)).fetchone()
            if results and len(results) == 1:
                return results[0]
            else:
                raise ValueError

    def by_sample_id(self, sample_id: SampleId) -> List[Dict]:
        sql_query = f"SELECT body FROM {self.table_name} WHERE sample_id=?"
        with self.connection as connection:
            results = connection.execute(sql_query, (sample_id.contents.__str__())).fetchall()
            if results:
                return [row[0] for row in results]
            else:
                raise ValueError

    def search_by_extended_criteria(self, technique_id: Optional[List[TechniqueId]] = None,
                                    reading_type: Optional[List[ReadingType]] = None,
                                    sample_id: Optional[SampleId] = None,
                                    from_date: Optional[datetime] = None,
                                    to_date: Optional[datetime] = None,
                                    date_order_by: Optional[OrderBy] = None) -> List[Dict]:
        technique_id_condition = f"technique_id IN ({(',?' * len(technique_id))[1:]})" if technique_id is not None else None
        reading_type_condition = f"reading_type IN ({(',?' * len(reading_type))[1:]})" if reading_type is not None else None
        sample_id_condition = """sample_id=?""" if sample_id is not None else None
        date_condition = """occurred_at >= datetime(?) AND occurred_at <= datetime(?)""" if from_date is not None else None
        condition = " AND ".join(
            filter(None, [technique_id_condition, reading_type_condition, sample_id_condition, date_condition]))
        condition_values = list(
            reduce(lambda acc, x: acc + x,
                   [value for value in [
                       list(map(lambda x: x.serialize(), technique_id)) if technique_id is not None else None,
                       list(map(lambda x: x.serialize(), reading_type)) if reading_type is not None else None,
                       [sample_id.serialize()] if sample_id is not None else None,
                       [from_date] if from_date is not None else None,
                       [to_date] if to_date is not None else None
                   ] if value is not None],
                   []))
        order_by = "ORDER BY occurred_at DESC" if date_order_by == OrderBy.DESC else "ORDER BY occurred_at ASC"
        sql_query = f"""
                    SELECT body 
                    FROM {self.table_name} 
                    WHERE {condition}
                    {order_by}
                """
        try:
            with self.connection as connection:
                return [row[0] for row in connection.execute(sql_query, condition_values).fetchall()]
        except Exception as err:
            custom_error = AppValidationMessages.historical_data().search_by_extended_criteria()
            message = f"{custom_error.message} {err}"
            raise CustomException(message, custom_error.error_type, custom_error.code,
                                  custom_error.source, custom_error.list_value)

    def save(self, record: HistoricalRecord) -> None:
        sql_query = f"""
            INSERT INTO {self.table_name} 
            (id, reading_type, technique_id, sample_id, occurred_at, body) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE 
            SET reading_type=excluded.reading_type, 
                technique_id=excluded.technique_id, 
                occurred_at=excluded.occurred_at,
                sample_id=excluded.sample_id, 
                body=excluded.body;
        """
        with self.connection as connection:
            connection.execute(sql_query, (
                record.id,
                record.reading_type.serialize(),
                record.technique_id.serialize(),
                record.sample_id.serialize() if record.sample_id else None,
                record.occurred_at,
                record,
            ))

    def delete(self, until: datetime) -> None:
        sql_query = f"""DELETE
                        FROM {self.table_name} 
                        WHERE occurred_at < ?
                    """
        with self.connection as connection:
            connection.execute(sql_query, [until]).fetchall()

    def delete_by_id(self, record_id: str) -> None:
        self.by_record_id(record_id)
        sql_query = f"""
            DELETE FROM {self.table_name} WHERE id=?;
        """
        with self.connection as connection:
            connection.execute(sql_query, (
                record_id,
            ))
