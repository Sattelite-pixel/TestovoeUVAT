-- Migration for existing databases (safe to re-run)
ALTER TABLE calculation_snapshots
    ADD COLUMN IF NOT EXISTS distribution_mode VARCHAR(32) NOT NULL DEFAULT 'leaves';
