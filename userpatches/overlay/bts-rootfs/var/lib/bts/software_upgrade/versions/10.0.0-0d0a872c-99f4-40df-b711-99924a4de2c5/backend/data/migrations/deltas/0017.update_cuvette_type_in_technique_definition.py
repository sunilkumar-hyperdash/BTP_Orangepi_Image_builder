"""
Add default value for cuvette type in technique_definition
Related to BTS-717 - BTS-23
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.cuvette_type import CuvetteType
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition


def migrate_cuvette_type(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "cuvette_type": CuvetteType.FLOW_CELL.value,
            "volume_correction_factor": 1.0
        }

    migrate_json_bodies(connection, "technique_definition", "id", mapper, TechniqueDefinition)


steps = [
    step(migrate_cuvette_type)
]