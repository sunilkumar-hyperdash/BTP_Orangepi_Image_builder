import csv
from collections import OrderedDict
from dataclasses import replace
from typing import Dict

from adapter.output.ascustomdict import ascustomdict
from apps.api.app.api_type_hooks import TypeHooks
from apps.api.app.tools import from_untyped_dict
from domain.device.flow_cell_cuvette import FlowCellCuvette
from domain.device.read.technique.concentration.calibration.factor import FactorRange
from domain.device.read.technique.concentration.concentration import Concentration
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition import \
    TechniqueDefinition
from domain.device.read.technique.concentration.technique.technique_definition.technique_definition_carryover import \
    TechniqueDefinitionCarryover
from domain.device.read.technique.concentration.technique.technique_definition.types import CalibrationPoint, \
    QualityControlPoint, EnabledDisabledTypes


def replace_null_by_none(csv_row):
    return OrderedDict((key, None) if value == 'null' else (key, value) for key, value in csv_row.items())


def create_techniques_dict_from_csv(type_hooks: TypeHooks, input_file):
    data = []
    with open(input_file) as csv_file:
        csv_reader = csv.DictReader(csv_file)
        for csv_row in csv_reader:
            data.append(ascustomdict(parse_a_technique_definitions_csv_row(type_hooks, csv_row)))
    return data


def get_calibration_point_definition(csv_row, number: int) -> CalibrationPoint:
    return CalibrationPoint(
        number=number,
        concentration=Concentration(csv_row[f'standard_calibration_points__concentration_{number}']) if csv_row[
                                                                                                            f'standard_calibration_points__concentration_{number}'] is not None else None,
        lot=csv_row[f'standard_calibration_points__lot_{number}'],
        enabled=EnabledDisabledTypes(csv_row[f'standard_calibration_points__enabled_{number}'])
    )


def get_quality_control_point_definition(csv_row, number: int) -> QualityControlPoint:
    return QualityControlPoint(
        quality_control_level=number,
        enabled=EnabledDisabledTypes(csv_row[f'quality_control_definition__enabled_{number}']),
        lot=csv_row[f'quality_control_definition__lot_{number}'],
        success_lower_limit=Concentration(csv_row[f'quality_control_definition__success_lower_limit_{number}']) if
        csv_row[f'quality_control_definition__success_lower_limit_{number}'] is not None else None,
        success_upper_limit=Concentration(csv_row[f'quality_control_definition__success_upper_limit_{number}']) if
        csv_row[f'quality_control_definition__success_upper_limit_{number}'] is not None else None,
    )


def get_technique_definition_carryover_flow_cell_cuvette(csv_row, number: int) -> FlowCellCuvette:
    return FlowCellCuvette(csv_row[f'cuvette_carryover__key_{number}'])


def get_technique_definition_carryover(csv_row, number:int) -> TechniqueDefinitionCarryover:
    return TechniqueDefinitionCarryover(
            carryover_movement=EnabledDisabledTypes(csv_row[f'cuvette_carryover__carryover_movement_{number}']),
            forward_steps_correction=int(csv_row[f'cuvette_carryover__forward_steps_correction_{number}']),
            backward_steps_correction=int(csv_row[f'cuvette_carryover__backward_steps_correction_{number}'])
        )


def parse_a_technique_definitions_csv_row(type_hooks: TypeHooks, csv_row) -> TechniqueDefinition:
    try:
        sanitized_row = replace_null_by_none(csv_row)
        technique: TechniqueDefinition = (from_untyped_dict(type_hooks,
                                                            TechniqueDefinition,
                                                            sanitized_row))
        technique = replace(technique,
                            standard_calibration_points=list(
                                map(lambda point: get_calibration_point_definition(sanitized_row, point),
                                    range(1, 6))),
                            quality_control_definition=list(
                                map(lambda point: get_quality_control_point_definition(sanitized_row, point),
                                    range(1, 4))),
                            factor_range=FactorRange(
                                lower_limit=csv_row["factor_min"],
                                upper_limit=csv_row["factor_max"]) if csv_row["factor_min"] != "null" else None,
                            cuvette_carryover=dict(
                                map(lambda point: (get_technique_definition_carryover_flow_cell_cuvette(sanitized_row,
                                                                                                        point),
                                                   get_technique_definition_carryover(sanitized_row, point)),
                                    range(1, 3)))
                            )

        return technique
    except ValueError as exception:
        print(f'Error processing: {exception}row:{csv_row}')
