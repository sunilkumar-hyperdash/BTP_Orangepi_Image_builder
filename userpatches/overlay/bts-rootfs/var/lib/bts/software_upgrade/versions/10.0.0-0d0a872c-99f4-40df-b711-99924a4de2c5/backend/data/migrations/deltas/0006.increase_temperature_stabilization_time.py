"""
Increase temperature stabilization time from 3 minutes to 5 minutes.
Related to BTS-353
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.parameters.device_parameters import DeviceParameters


def migrate_temperature_stabilization_time(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "temperature_stabilization_time": 300
        }

    migrate_json_bodies(connection, "device_parameters", "id", mapper, DeviceParameters)


steps = [
    step(migrate_temperature_stabilization_time)
]
