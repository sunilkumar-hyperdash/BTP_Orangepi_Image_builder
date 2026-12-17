"""
update historical_record to be compatible with new release
"""
from sqlite3 import Connection
from typing import Optional

from yoyo import step

from data.migrations.utils import migrate_json_bodies
from domain.measure.concentration.historical_data.historical_record import HistoricalRecord


def __get_historical_record_occurred_at(body: dict) -> Optional[str]:
    return body['occurred_at'] if 'occurred_at' in body else None


def __get_historical_record_measure_occurred_at(body: dict) -> Optional[str]:
    return body['measure']['occurred_at'] if 'measure' in body and 'occurred_at' in body['measure'] else None


def __get_light_reading_occurred_at(body: dict) -> Optional[str]:
    occurred_at = __get_historical_record_measure_occurred_at(body)
    if occurred_at is None:
        occurred_at = __get_historical_record_occurred_at(body)
    return occurred_at


def __exists_measure_in_historical_record(body: dict) -> bool:
    return 'measure' in body and body['measure']


def __exists_baseline_reading_in_measure(body: dict) -> bool:
    return 'baseline_reading' in body['measure'] and body['measure']['baseline_reading']


def __exists_main_reading_in_baseline_reading(body: dict) -> bool:
    return 'main' in body['measure']['baseline_reading'] and body['measure']['baseline_reading']['main']


def __exists_reference_reading_in_baseline_reading(body: dict) -> bool:
    return 'reference' in body['measure']['baseline_reading'] and body['measure']['baseline_reading']['reference']


def __exists_replicas_in_measure(body: dict) -> bool:
    return 'replicas' in body['measure'] and body['measure']['replicas']


def __exists_readings_in_measure(body: dict) -> bool:
    return 'readings' in body['measure'] and body['measure']['readings']


def __update_readings_occurred_at(readings: list, occurred_at: str) -> None:
    for index, reading in enumerate(readings):
        reading['occurred_at'] = occurred_at
        reading['time'] = f'{index}'


def add_occurred_at_to_historical_record(connection: Connection) -> None:
    def mapper(body: dict) -> Optional[dict]:
        record = {**body}
        try:
            if not __exists_measure_in_historical_record(record):
                return record

            occurred_at = __get_light_reading_occurred_at(record)
            if __exists_baseline_reading_in_measure(record):
                # Bichromatic
                if __exists_main_reading_in_baseline_reading(record):
                    record['measure']['baseline_reading']['main']['occurred_at'] = occurred_at
                    if __exists_reference_reading_in_baseline_reading(record):
                        record['measure']['baseline_reading']['reference']['occurred_at'] = occurred_at
                else:
                    # Monochromatic
                    record['measure']['baseline_reading']['occurred_at'] = occurred_at

            if __exists_replicas_in_measure(record):
                for replica in record['measure']['replicas']:
                    __update_readings_occurred_at(replica['readings'], occurred_at)

            if __exists_readings_in_measure(record):
                __update_readings_occurred_at(record['measure']['readings'], occurred_at)

        except Exception:
            return {**body}

        return record

    migrate_json_bodies(connection, "historical_record", "id", mapper, HistoricalRecord)


steps = [
    step(add_occurred_at_to_historical_record),
]
