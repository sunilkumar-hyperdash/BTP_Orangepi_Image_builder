"""
market_release_1 compatibility update
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.device.read.technique.concentration.concentration import sigma, Concentration, average
from domain.device.read.technique.concentration.technique.technique_parameters.technique_parameters import TechniqueParameters
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord
from domain.measure.concentration.quality_control.quality_control_measure import QualityControlMeasure


def ensure_standard_factors_are_lists(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {
            **body,
            "standard_factors": body["standard_factors"] or []
        }

    migrate_json_bodies(connection, "technique_parameters", "technique_id", mapper, TechniqueParameters)


def remove_incompatible_historical_record_entries(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        return {**body} if "technique_parameters" in body else None

    migrate_json_bodies(connection, "historical_record", "id", mapper, HistoricalRecord)


def recalculate_missing_quality_control_values(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        lower_limit = Concentration(body["success_lower_limit"])
        upper_limit = Concentration(body["success_upper_limit"])
        concentration = Concentration(body["concentration"])
        return {
            **body,
            "sigma": sigma(lower_limit, upper_limit, concentration),
            "success_average": average(lower_limit, upper_limit).value
        }

    migrate_json_bodies(connection, "quality_control", ["technique_id", "procedure_id", "level"], mapper, QualityControlMeasure)


steps = [
    step(ensure_standard_factors_are_lists),
    step(remove_incompatible_historical_record_entries),
    step(recalculate_missing_quality_control_values)
]
