"""
Add table to store firmware version
"""


from yoyo import step


__depends__ = {"0001.big-bang"}


steps = [
    step(
        "CREATE TABLE IF NOT EXISTS firmware_version ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, firmware_version VARCHAR(100), "
        "created_at DATETIME DEFAULT CURRENT_TIMESTAMP)"
    ),
]
