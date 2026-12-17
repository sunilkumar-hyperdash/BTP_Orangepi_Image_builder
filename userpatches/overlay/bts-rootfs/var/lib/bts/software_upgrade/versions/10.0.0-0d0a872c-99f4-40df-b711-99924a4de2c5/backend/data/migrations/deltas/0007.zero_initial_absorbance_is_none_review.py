"""
HotFix
Initial absorbance == 0 means no initial absorbance configured
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


def migrate_zero_initial_absorbance_is_none(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "initial_absorbance": None if body["initial_absorbance"] == 0 else body["initial_absorbance"]
        }

    migrate_json_bodies(connection, "technique_definition", "id", mapper, TechniqueDefinition)


steps = [
    step(migrate_zero_initial_absorbance_is_none)
]
