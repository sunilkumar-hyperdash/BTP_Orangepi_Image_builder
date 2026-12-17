from typing import Tuple, List

from injector import inject
from polypie import polymorphic

from common.cqrs.effects import Effect
from domain.constants.carryover_volume import CARRYOVER_SAMPLE_VOLUMES
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition_carryover_sample_volume_updater import \
    TechniqueDefinitionCarryoverSampleVolumeUpdater
from domain.device.read.technique.concentration.technique.technique_definition.techniques_carryover_volume_updated import \
    TechniquesCarryoverVolumeUpdated
from domain.device.settings.device_settings import DeviceSettings
from domain.device.settings.settings_repository import DeviceSettingsRepository
from domain.device.settings.update_device_settings import UpdateDeviceSettings
from domain.device.settings.device_settings_updated import DeviceSettingsUpdated

class DeviceSettingsUpdater:
    @inject
    def __init__(self,
                 device_settings_repository: DeviceSettingsRepository,
                 technique_carryover_volume_updater: TechniqueDefinitionCarryoverSampleVolumeUpdater,
                 technique_definitions_repository: TechniqueDefinitionsRepository):
        self.device_settings_repository = device_settings_repository
        self.technique_carryover_volume_updater = technique_carryover_volume_updater
        self.technique_definitions_repository = technique_definitions_repository

    @polymorphic
    def execute(self, command: UpdateDeviceSettings) -> Tuple[None, List[Effect]]:
        original_settings = self.device_settings_repository.get()
        updated_settings = DeviceSettings(**command.__dict__)
        self.device_settings_repository.save(updated_settings)
        if original_settings.flow_cell_cuvette != updated_settings.flow_cell_cuvette:
            updated_techniques = self.__update_technique_carryover_volume()
            return None, [TechniquesCarryoverVolumeUpdated(techniques_definition=updated_techniques), DeviceSettingsUpdated(device_settings=updated_settings)]
        return None, [DeviceSettingsUpdated(device_settings=updated_settings)]

    def __update_technique_carryover_volume(self) -> List[TechniqueDefinition]:
        carryover_technique_ids = list(CARRYOVER_SAMPLE_VOLUMES.keys())
        updated_techniques = []
        for technique_id in carryover_technique_ids:
            technique = self.technique_definitions_repository.by_id(technique_id)
            updated_technique = self.technique_carryover_volume_updater.update(technique)
            self.technique_definitions_repository.save(updated_technique)
            updated_techniques.append(updated_technique)
        return updated_techniques

