-- Ejecuta este script en el SQL Editor de tu proyecto en Supabase
CREATE TABLE IF NOT EXISTS saved_evaluations (
    id TEXT PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    establishment TEXT NOT NULL,
    area TEXT NOT NULL,
    surface TEXT NOT NULL,
    fr_before DOUBLE PRECISION NOT NULL,
    fr_after DOUBLE PRECISION NOT NULL,
    reduction DOUBLE PRECISION,
    metadata_json JSONB NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_saved_evaluations_created_at
    ON saved_evaluations (created_at DESC);

ALTER TABLE saved_evaluations ENABLE ROW LEVEL SECURITY;
