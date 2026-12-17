from dataclasses import replace

from injector import inject

from domain.constants.carryover_volume import CARRYOVER_SAMPLE_VOLUMES
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.types import TechniqueId
from domain.device.settings.settings_repository import DeviceSettingsRepository


class TechniqueDefinitionCarryoverSampleVolumeUpdater:
    @inject
    def __init__(self, device_settings: DeviceSettingsRepository):
        self.device_settings = device_settings

    def update(self, technique: TechniqueDefinition) -> TechniqueDefinition:
        if technique.id not in CARRYOVER_SAMPLE_VOLUMES:
            return technique
        new_technique = replace(technique,
                               sample_volume=self._get_carryover_sample_volume(technique.id))
        return new_technique


    def _get_carryover_sample_volume(self, id: TechniqueId) -> int:
        settings = self.device_settings.get()
        if settings.flow_cell_cuvette.value not in CARRYOVER_SAMPLE_VOLUMES[id]:
            raise ValueError(f"Flow cell cuvette {settings.flow_cell_cuvette} not found in carryover technique")

        return CARRYOVER_SAMPLE_VOLUMES[id][settings.flow_cell_cuvette.value]