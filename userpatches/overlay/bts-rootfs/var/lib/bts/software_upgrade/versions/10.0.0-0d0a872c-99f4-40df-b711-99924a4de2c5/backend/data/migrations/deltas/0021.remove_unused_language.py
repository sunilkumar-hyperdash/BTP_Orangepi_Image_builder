from json import dumps
from sqlite3 import Connection

from yoyo import step

from data.migrations.sql_utils import raw_fetch_all
from data.migrations.utils import raw_execute

REMOVED_LANGUAGES = ['ta-IN', 'hi-IN']
DEFAULT_LANGUAGE = 'en'


def replace_unused_languages_to_en(connection: Connection) -> None:
    sql_query = "SELECT * FROM main.device_settings WHERE id=1"
    device_settings = raw_fetch_all(connection=connection, sql_query=sql_query)
    if not device_settings:
        return None

    device_settings = device_settings[0]
    body = device_settings["body"]
    if "language" in body:
        current_lang = body["language"]
        if current_lang in REMOVED_LANGUAGES:
            body["language"] = DEFAULT_LANGUAGE
        raw_execute(connection, "UPDATE main.device_settings SET body = ? WHERE id = 1", [dumps(body)])


steps = [
    step(replace_unused_languages_to_en)
]
