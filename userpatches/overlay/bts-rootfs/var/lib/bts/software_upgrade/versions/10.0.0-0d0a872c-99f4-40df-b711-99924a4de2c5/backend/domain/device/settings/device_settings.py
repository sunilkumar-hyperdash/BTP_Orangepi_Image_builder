from dataclasses import dataclass, field

from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.read.technique.concentration.technique.technique_definition.types import EnabledDisabledTypes


@dataclass(frozen=True)
class DeviceSettings:
    cloud_client_enabled: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    language: str = field(default='en')
    print_measures: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    report_head_line: str = field(default='')
    require_operator_code: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    require_sample_id: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    time_zone: str = field(default='Africa/Ceuta')
    wash_volume: int = field(default=1000)
    autogenerate_sample_id: EnabledDisabledTypes = field(default=EnabledDisabledTypes.DISABLED)
    flow_cell_cuvette: FlowCellCuvette = field(default=FlowCellCuvette.FLOW_CELL_CUVETTE_32)
