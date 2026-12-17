import json
from pathlib import Path
from sqlite3 import Connection
from yoyo import step


def __load_file(file_path: str) -> dict:
    with open(file_path) as file_contents:
        return json.load(file_contents)


def __insert_technique_definition(connection: Connection, technique_definition: dict) -> None:
    connection.execute(
        """
        INSERT INTO technique_definition (id, body)
        VALUES (?, ?)
        """,
        (technique_definition["id"], json.dumps(technique_definition))
    )


def __insert_technique_parameter(connection: Connection, technique_parameter: dict) -> None:
    default_parameters = {
        "technique_id": technique_parameter["id"],
        "reagent_blank_absorbance": None,
        "reagent_blank_date": None,
        "factor": None,
        "factor_date": None,
        "calibration_errors": [],
        "standard_date": None,
        "standard_calibration": [],
        "standard_factors": [],
        "needs_calibration": True}
    connection.execute(
        """
        INSERT INTO technique_parameters (technique_id, body)
        VALUES (?, ?)
        """,
        (technique_parameter["id"], json.dumps(default_parameters))
    )


def add_official_techniques(connection: Connection) -> None:
    file_technique_definitions = "factory_technique_definition_002.json"
    path = "../../../data/"
    base_path = Path(__file__).parent
    data = __load_file(str(base_path / path / file_technique_definitions))
    for technique_definition in data:
        __insert_technique_definition(connection, technique_definition)
        __insert_technique_parameter(connection, technique_definition)


steps = [
    step(add_official_techniques)
]
