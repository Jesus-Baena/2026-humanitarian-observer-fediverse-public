-- ============================================================
-- Migration: 006 - Archive of report files (PDFs / maps / images) in R2
-- Target:    Postgres service `storage_postgres` (port 5432)
--
-- Run connected to reliefweb:
--   psql -h storage_postgres -U postgres -d reliefweb \
--     -f 006_create_report_files_table.sql
--
-- Tracks every report attachment we have copied into object storage (R2),
-- one row per (report, source file). The bytes live in R2 under object_key;
-- this table is the index + provenance (original_url, sha256, size).
-- Populated by the bot when ARCHIVE_FILES is enabled. See bot/storage.py.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS humanitarian_reports;

CREATE TABLE IF NOT EXISTS humanitarian_reports.report_files (
    id           BIGSERIAL    PRIMARY KEY,
    report_id    BIGINT       REFERENCES humanitarian_reports.reports (id) ON DELETE CASCADE,
    guid         TEXT         NOT NULL,
    kind         TEXT         NOT NULL DEFAULT 'attachment',  -- 'attachment' | 'image'
    original_url TEXT         NOT NULL,
    object_key   TEXT         NOT NULL,   -- key within the R2 bucket
    filename     TEXT,
    mimetype     TEXT,
    size_bytes   BIGINT,
    sha256       TEXT,
    archived_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- One archived copy per (report, source url) — makes archiving idempotent.
CREATE UNIQUE INDEX IF NOT EXISTS hr_report_files_guid_url_idx
    ON humanitarian_reports.report_files (guid, original_url);
CREATE INDEX IF NOT EXISTS hr_report_files_report_id_idx
    ON humanitarian_reports.report_files (report_id);
CREATE INDEX IF NOT EXISTS hr_report_files_archived_at_idx
    ON humanitarian_reports.report_files (archived_at DESC);

GRANT SELECT, INSERT ON TABLE humanitarian_reports.report_files TO observer_reports_app;
GRANT USAGE, SELECT ON SEQUENCE humanitarian_reports.report_files_id_seq TO observer_reports_app;
