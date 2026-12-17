from __future__ import annotations

import json
import logging
import os
from logging import getLogger
from typing import Type, TypeVar

from yoyo import get_backend, read_migrations

from apps.api.app.tools import from_untyped_dict
from apps.api.database import drop_all_sqlite_tables
from common.db.bullshit import raw_execute
from domain.device.operations.recent_techniques.recent_techniques import RecentTechniques
from domain.device.parameters.device_parameters import DeviceParameters
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import \
    TechniqueParameters
from domain.device.settings.device_settings import DeviceSettings
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure

T = TypeVar("T")


class SchemaUpdater:
    db_path: str
    rows_to_check: int
    deltas_folder = f"{os.path.dirname(__file__)}/../../data/migrations/deltas"

    def __init__(self, db_path: str, rows_to_check: int) -> None:
        self.db_path = db_path
        self.rows_to_check = rows_to_check
        # Make yoyo less verbose, as it provides too much information
        logger = getLogger("yoyo.migrations")
        logger.setLevel(logging.WARNING)
        self.backend = get_backend(f"sqlite:///{db_path.replace('file:', '')}")

    def update_schema(self) -> None:
        self._apply_migrations(self.db_path)
        self._verify_all_tables_are_compatible()

    def reset_database(self):
        connection = self.backend.connection
        drop_all_sqlite_tables(connection)
        self.backend.create_lock_table()
        self.update_schema()

    def _apply_migrations(self, db_path: str) -> None:
        migrations = read_migrations(self.deltas_folder)

        if not migrations:
            raise Exception("No migrations have been found")

        # Devices in the wild already have a working DB, but may not received any migration.
        # Given that we want to manage the DB entirely with the migrations from now on, we'll
        # mark the first migration as executed to avoid executing it twice (and failing because
        # the initial tables already exist).
        if self._db_contains_big_bang() and not self._have_migrations_been_ran_before():
            self._mark_big_bang_as_run()
        with self.backend.lock():
            self.backend.apply_migrations(self.backend.to_apply(migrations))

    def _have_migrations_been_ran_before(self):
        return "_yoyo_migration" in self.backend.list_tables()

    def _db_contains_big_bang(self):
        return "device_settings" in self.backend.list_tables()

    def _mark_big_bang_as_run(self):
        big_bang_migration = [m for m in read_migrations(self.deltas_folder) if m.id == "0001.big-bang"][0]
        self.backend.mark_one(big_bang_migration)

    # TODO: use existing repositories?
    # We may have missed an update to be made to the database, which may leave the system unusable.
    # To provide an extra layer of confidence we try to re-hydrate everything from the database.
    def _verify_all_tables_are_compatible(self):
        self._verify_table("device_parameters", DeviceParameters)
        self._verify_table("device_settings", DeviceSettings)
        self._verify_table("historical_record", HistoricalRecord)
        self._verify_table("quality_control", QualityControlMeasure)
        self._verify_table("recent_techniques", RecentTechniques)
        self._verify_table("technique_definition", TechniqueDefinition)
        self._verify_table("technique_parameters", TechniqueParameters)

    # TODO: copy-pasted from data/migrations/utils.py, unify functions?
    def _verify_table(self, table, type: Type[T]):
        # From https://docs.python.org/3/library/sqlite3.html#sqlite3.Connection.row_factory
        def dict_factory(cursor, row):
            d = {}
            for idx, col in enumerate(cursor.description):
                d[col[0]] = row[idx]
            return d

        connection = self.backend.connection
        c = connection.cursor()
        c.row_factory = dict_factory
        # During development we probably want to check all rows to increase confidence.
        # In real migrations though, we may prefer to check fewer rows in case the database is large
        # and the overhead generates uncontrolled issues (overheating, timeouts, etc.).
        raw_execute(connection, f"SELECT * FROM {table} ORDER BY RANDOM() LIMIT {self.rows_to_check}")
        rows = c.fetchall()
        for raw_row in rows:
            body = json.loads(raw_row["body"])
            from_untyped_dict(type, body)
