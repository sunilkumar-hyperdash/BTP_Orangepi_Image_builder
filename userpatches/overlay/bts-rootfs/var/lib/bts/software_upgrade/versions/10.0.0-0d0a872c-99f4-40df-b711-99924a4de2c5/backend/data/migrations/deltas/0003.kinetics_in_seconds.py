"""
Change kinetics reading time from minutes to seconds
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


def migrate_kinetics_reading_time(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "reading_time": body["reading_time"] * (60 if body["measure_type"] == "KINETIC" else 1)
        }

    migrate_json_bodies(connection, "technique_definition", "id", mapper, TechniqueDefinition)


steps = [
    step(migrate_kinetics_reading_time)
]
