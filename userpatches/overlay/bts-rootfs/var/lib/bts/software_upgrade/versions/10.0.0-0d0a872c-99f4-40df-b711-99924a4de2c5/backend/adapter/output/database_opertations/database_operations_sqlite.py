from sqlite3 import Connection

from injector import inject

from adapter.output.database_opertations.database_operations import DatabaseOperations


class DatabaseOperationsSQLite(DatabaseOperations):
    @inject
    def __init__(self, connection: Connection):
        self._connection = connection

    def vacuum(self):
        self._connection.execute('VACUUM')
        self._connection.commit()

    def disable_writes(self):
        c = self._connection.cursor()
        c.execute("PRAGMA writable_schema = 0;")
        self._connection.commit()

    def truncate_all_business_tables(self):
        c = self._connection.cursor()
        c.execute("PRAGMA writable_schema = 1;")
        tables = c.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table') AND name NOT LIKE '%yoyo%';").fetchall()
        for name in tables:
            c.execute(f"DELETE FROM {name[0]};")
        self.disable_writes()
        self.vacuum()
