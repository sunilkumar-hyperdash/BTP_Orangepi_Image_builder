import json
from sqlite3.dbapi2 import Connection
from typing import Callable, TypeVar, Type, Optional, List, Union

from common.db.bullshit import raw_execute

T = TypeVar("T")


def migrate_json_bodies(
        connection: Connection,
        table: str,
        index_column: Union[str, List[str]],
        mapper: Callable[[dict], Optional[dict]],
        type: Type[T]) -> None:
    # From https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.row_factory
    def dict_factory(cursor, row):
        d = {}
        for idx, col in enumerate(cursor.description):
            d[col[0]] = row[idx]
        return d

    c = connection.cursor()
    c.row_factory = dict_factory
    raw_execute(c, f"SELECT * FROM {table}")
    rows = c.fetchall()
    for raw_row in rows:
        body = json.loads(raw_row["body"])
        new_body = mapper(body)

        if isinstance(index_column, str):
            selector = f"{index_column} = '{raw_row[index_column]}'"
        else:
            selector = " AND ".join([f"{index} = '{raw_row[index]}'" for index in index_column])

        if new_body:
            c.execute(f"UPDATE {table} SET body = ? WHERE {selector}", [json.dumps(new_body)])
        else:
            c.execute(f"DELETE FROM {table} WHERE {selector}")
