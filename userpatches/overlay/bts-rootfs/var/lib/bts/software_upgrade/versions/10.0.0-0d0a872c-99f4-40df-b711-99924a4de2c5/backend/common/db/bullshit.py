import copy
import sqlite3
from sqlite3 import Connection


def raw_execute(connection: Connection, *args, **kwargs) -> None:
    converters = copy.deepcopy(sqlite3.converters)

    # Remove all custom converters and return the raw value from database
    for converter_name in converters.keys():
        sqlite3.register_converter(converter_name, lambda x: x)

    connection.execute(*args, **kwargs)

    # Re-register converters after having performed raw query
    for converter_name, converter in converters.items():
        sqlite3.register_converter(converter_name, converter)
