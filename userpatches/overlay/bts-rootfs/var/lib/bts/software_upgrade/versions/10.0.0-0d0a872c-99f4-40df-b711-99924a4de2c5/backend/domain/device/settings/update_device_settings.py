from dataclasses import dataclass

from common.cqrs.effects import Command
from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.read.technique.concentration.technique.technique_definition.types import EnabledDisabledTypes


@dataclass(frozen=True)
class UpdateDeviceSettings(Command):
    language: str
    cloud_client_enabled: EnabledDisabledTypes
    print_measures: EnabledDisabledTypes
    report_head_line: str
    wash_volume: int
    require_sample_id: EnabledDisabledTypes
    require_operator_code: EnabledDisabledTypes
    autogenerate_sample_id: EnabledDisabledTypes
    time_zone: str
    flow_cell_cuvette: FlowCellCuvette
