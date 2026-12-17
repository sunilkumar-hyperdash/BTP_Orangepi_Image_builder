-- Big bang

CREATE TABLE device_parameters (
    id INT UNIQUE,
    body DEVICE_PARAMETERS
);

CREATE TABLE device_settings (
    id INT UNIQUE,
    body DEVICE_SETTINGS
);

CREATE TABLE historical_record (
    id TEXT UNIQUE,
    technique_id TEXT,
    reading_type TEXT,
    sample_id TEXT,
    occurred_at DATETIME,
    body HISTORICAL_RECORD
);
CREATE INDEX idx_historical_record_occurred_at on historical_record (occurred_at);
CREATE INDEX idx_historical_record_sample_id on historical_record (sample_id);
CREATE INDEX idx_historical_record_reading_type on historical_record (reading_type);
CREATE INDEX idx_historical_record_technique_id on historical_record (technique_id);

CREATE TABLE quality_control (
    procedure_id TEXT,
    technique_id TEXT,
    occurred_at DATETIME,
    level INTEGER,
    body QUALITY_CONTROL_MEASURE
);
CREATE UNIQUE INDEX idx_quality_control_technique_id_procedure_id_level on quality_control (technique_id, procedure_id, level);

CREATE TABLE recent_techniques (
    id INT UNIQUE,
    body RECENT_TECHNIQUES
);

CREATE TABLE technique_definition (
    id TEXT PRIMARY KEY,
    body TECHNIQUE_DEFINITION
);

CREATE TABLE technique_parameters (technique_id TEXT PRIMARY KEY, body TECHNIQUE_PARAMETERS);

CREATE TABLE firmware_version (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    firmware_version TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
