"""
Add default value for flow_cell_cuvette in device_settings
Related to BTS-711
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.settings.device_settings import DeviceSettings


def migrate_flow_cell_cuvette(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "flow_cell_cuvette": FlowCellCuvette.FLOW_CELL_CUVETTE_18.value
        }

    migrate_json_bodies(connection, "device_settings", "id", mapper, DeviceSettings)


steps = [
    step(migrate_flow_cell_cuvette)
]