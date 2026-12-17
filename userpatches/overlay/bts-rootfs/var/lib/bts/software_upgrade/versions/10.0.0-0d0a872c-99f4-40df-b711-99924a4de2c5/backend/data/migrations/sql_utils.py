import json
import sqlite3
from sqlite3 import Connection
from sqlite3.dbapi2 import Cursor
from typing import  TypeVar, List, Union, Dict

T = TypeVar("T")


# From https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.row_factory
def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d


def raw_execute(connection: Union[Connection, Cursor], *args, **kwargs) -> None:
    converters = {key: converter for key, converter in sqlite3.converters.items()}

    # Remove all custom converters and return the raw value from database
    for converter_name in converters.keys():
        sqlite3.register_converter(converter_name, lambda x: x)

    connection.execute(*args, **kwargs)

    # Re-register converters after having performed raw query
    for converter_name, converter in converters.items():
        sqlite3.register_converter(converter_name, converter)


def raw_execute_many(connection: Union[Connection, Cursor], *args, **kwargs) -> None:
    converters = {key: converter for key, converter in sqlite3.converters.items()}

    # Remove all custom converters and return the raw value from database
    for converter_name in converters.keys():
        sqlite3.register_converter(converter_name, lambda x: x)

    connection.executemany(args[0], args[1])

    # Re-register converters after having performed raw query
    for converter_name, converter in converters.items():
        sqlite3.register_converter(converter_name, converter)


def __raw_fetch(connection: Connection, sql_query: str, *args, **kwargs) -> Cursor:
    cursor = connection.cursor()
    cursor.row_factory = dict_factory
    raw_execute(cursor, sql_query, *args, **kwargs)

    return cursor


def raw_fetch_all(connection: Connection, sql_query: str, *args, **kwargs) -> List[Dict]:
    cursor = __raw_fetch(connection, sql_query, *args, **kwargs)
    return [{**result, "body": json.loads(result["body"])} for result in cursor.fetchall()]


def raw_fetch_count(connection: Connection, table: str, *args, **kwargs) -> int:
    cursor = __raw_fetch(connection, f"SELECT COUNT(*) FROM {table}", *args, **kwargs)
    result = cursor.fetchone()

    return 0 if result is None else result[list(result.keys())[0]]
