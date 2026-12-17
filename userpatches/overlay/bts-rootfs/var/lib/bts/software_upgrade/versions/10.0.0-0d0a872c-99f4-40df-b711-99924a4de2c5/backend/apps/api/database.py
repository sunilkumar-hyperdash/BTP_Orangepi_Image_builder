import json
from pathlib import Path
from sqlite3.dbapi2 import Connection

from injector import Injector

from apps.api.app.api_type_hooks import TypeHooks, ApiTypeHooksFetcher
from apps.api.app.tools import hydrate_object
from apps.api.config.photometer_config import PhotometerConfig
from common.cqrs.command_bus.domain.command_bus import CommandBus
from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.parameters.device_parameters import default_device_parameters
from domain.device.parameters.parameters_repository import DeviceParametersRepository
from domain.device.read.technique.concentration.technique.technique_definition.repositories import \
    TechniqueDefinitionsRepository
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition_carryover_sample_volume_updater import \
    TechniqueDefinitionCarryoverSampleVolumeUpdater
from domain.device.read.technique.concentration.technique.technique_definition.update_technique_command import \
    UpdateTechniqueDefinitionCommand
from domain.device.settings.device_settings import DeviceSettings
from domain.device.settings.settings_repository import DeviceSettingsRepository


def load_fixtures(injector: Injector):
    __save_device_settings(injector.get(DeviceSettingsRepository))
    __save_device_parameters(injector)
    __save_technique_definitions(injector)


def load_business_fixtures(injector: Injector, device_settings_from_DB: DeviceSettings):
    __save_device_settings(injector.get(DeviceSettingsRepository), device_settings_from_DB.flow_cell_cuvette)
    __save_technique_definitions(injector)


def __get_technique_definitions(injector: Injector):
    config = injector.get(PhotometerConfig)
    api_type_hooks = injector.get(ApiTypeHooksFetcher)()
    return factory_technique_definitions(config, api_type_hooks)


def __save_technique_definitions(injector: Injector):
    technique_definitions = __get_technique_definitions(injector)
    updater = injector.get(TechniqueDefinitionCarryoverSampleVolumeUpdater)
    updated_technique_definitions = [updater.update(technique) for technique in technique_definitions]
    [injector.get(TechniqueDefinitionsRepository).save(technique) for technique in updated_technique_definitions]
    [injector.get(CommandBus).handle(
        UpdateTechniqueDefinitionCommand(technique_definition=technique))
        for technique in updated_technique_definitions]


def __save_device_settings(repository: DeviceSettingsRepository, previous_flow_cell_cuvetter: FlowCellCuvette = None):
    device_settings = DeviceSettings() if previous_flow_cell_cuvetter is None else DeviceSettings(**{
        **DeviceSettings().__dict__,
        'flow_cell_cuvette': previous_flow_cell_cuvetter
    })

    repository.save(device_settings)


def __save_device_parameters(injector: Injector):
    injector.get(DeviceParametersRepository).save(default_device_parameters(injector.get(PhotometerConfig)))


def drop_all_sqlite_tables(connection: Connection):
    # Source: https://stackoverflow.com/a/548297
    c = connection.cursor()
    c.execute("PRAGMA writable_schema = 1;")
    c.execute("DELETE FROM sqlite_master WHERE type IN ('table', 'index', 'trigger');")
    c.execute("PRAGMA writable_schema = 0;")
    connection.commit()
    c.execute("VACUUM;")
    connection.commit()
    c.execute("PRAGMA INTEGRITY_CHECK;")
    connection.commit()


def truncate_all_business_tables(connection):
    c = connection.cursor()
    c.execute("PRAGMA writable_schema = 1;")
    tables = c.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table') AND name NOT LIKE '%yoyo%' AND name NOT LIKE 'device_parameters';").fetchall()
    for name in tables:
        c.execute(f"DELETE FROM {name[0]};")
    c.execute("PRAGMA writable_schema = 0;")
    connection.commit()
    c.execute("VACUUM;")
    connection.commit()


def __load_definitions(file_path, type_hooks: TypeHooks):
    with open(file_path) as file_contents:
        return [hydrate_object(type_hooks, TechniqueDefinition, technique) for technique in json.load(file_contents)]


def factory_technique_definitions(config: PhotometerConfig, type_hooks: TypeHooks):
    files_technique_definitions = ["factory_technique_definition.json",
                                   "factory_technique_definition_001.json",
                                   "factory_technique_definition_002.json"]
    file_technique_definition_development = "factory_technique_definition_for_development.json"
    path = "../../data/"
    base_path = Path(__file__).parent
    merged_definitions = []
    for file in files_technique_definitions:
        data = __load_definitions((base_path / f'{path}{file}').resolve(), type_hooks)
        merged_definitions.extend(data)
    if config.load_fixtures_development:
        dev_definitions = __load_definitions(
            (base_path / f'{path}{file_technique_definition_development}').resolve(), type_hooks)
        merged_definitions.extend(dev_definitions)
    return merged_definitions
