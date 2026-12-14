CREATE TABLE locations (
    location_id TEXT PRIMARY KEY,
    display_name TEXT NOT NULL CHECK (length(display_name) BETWEEN 1 AND 120),
    timezone_label TEXT NOT NULL CHECK (length(timezone_label) BETWEEN 1 AND 64),
    configured_counters INTEGER NOT NULL CHECK (configured_counters >= 1),
    is_active INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    location_kind TEXT NOT NULL CHECK (location_kind IN ('operational', 'synthetic_demo')),
    created_at TEXT NOT NULL
);

CREATE TABLE queue_snapshots (
    observation_id TEXT PRIMARY KEY,
    location_id TEXT NOT NULL REFERENCES locations(location_id),
    measured_at TEXT NOT NULL,
    ingested_at TEXT NOT NULL,
    queue_length INTEGER CHECK (queue_length >= 0),
    operational_counters INTEGER CHECK (operational_counters >= 0),
    busy_counters INTEGER CHECK (busy_counters >= 0),
    source_type TEXT NOT NULL CHECK (source_type IN ('real', 'synthetic')),
    provenance_ref TEXT NOT NULL,
    measurement_method TEXT NOT NULL CHECK (
        (source_type = 'synthetic' AND measurement_method = 'synthetic_demo') OR
        (source_type = 'real' AND measurement_method IN ('manual_count', 'system_counter'))
    ),
    measurement_status TEXT NOT NULL CHECK (measurement_status IN ('complete', 'partial', 'unavailable')),
    CHECK (busy_counters IS NULL OR
           (operational_counters IS NOT NULL AND busy_counters <= operational_counters)),
    CHECK (measured_at <= ingested_at),
    CHECK (
        (measurement_status = 'unavailable' AND queue_length IS NULL AND
         operational_counters IS NULL AND busy_counters IS NULL) OR
        (measurement_status = 'complete' AND queue_length IS NOT NULL AND
         operational_counters IS NOT NULL AND busy_counters IS NOT NULL) OR
        (measurement_status = 'partial' AND
         (queue_length IS NOT NULL OR operational_counters IS NOT NULL OR busy_counters IS NOT NULL) AND
         (queue_length IS NULL OR operational_counters IS NULL OR busy_counters IS NULL))
    )
);

CREATE INDEX idx_queue_snapshots_latest
    ON queue_snapshots(location_id, measured_at DESC, observation_id DESC);
CREATE INDEX idx_queue_snapshots_source_time
    ON queue_snapshots(source_type, measured_at DESC);
