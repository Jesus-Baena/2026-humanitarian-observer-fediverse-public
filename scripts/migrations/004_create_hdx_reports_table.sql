-- ============================================================
-- Migration: 004 - Create dedicated HDX reports table
-- Target:    Postgres service `storage_postgres` (port 5432)
--
-- Run connected to reliefweb:
--   psql -h storage_postgres -U postgres -d reliefweb \
--     -f 004_create_hdx_reports_table.sql
-- ============================================================

-- 1. Ensure dedicated schema exists
CREATE SCHEMA IF NOT EXISTS humanitarian_reports;

-- 2. Dedicated table for @data HDX dataset pipeline
CREATE TABLE IF NOT EXISTS humanitarian_reports.hdx_reports (
    id                BIGSERIAL    PRIMARY KEY,
    guid              TEXT         NOT NULL,
    title             TEXT,
    link              TEXT         NOT NULL,
    source_name       TEXT         NOT NULL,
    source_feed       TEXT,
    body              TEXT,
    body_length       INTEGER      GENERATED ALWAYS AS (LENGTH(body)) STORED,
    image_url         TEXT,
    published_at      TIMESTAMPTZ,
    fetched_at        TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    mastodon_account  TEXT,
    mastodon_url      TEXT,
    posted_at         TIMESTAMPTZ,
    api_payload       JSONB        NOT NULL,
    generated_summary TEXT,
    generated_tags    TEXT
);

-- Dedup + query indexes
CREATE UNIQUE INDEX IF NOT EXISTS hr_hdx_reports_guid_idx
    ON humanitarian_reports.hdx_reports (guid);
CREATE INDEX IF NOT EXISTS hr_hdx_reports_source_name_idx
    ON humanitarian_reports.hdx_reports (source_name);
CREATE INDEX IF NOT EXISTS hr_hdx_reports_fetched_at_idx
    ON humanitarian_reports.hdx_reports (fetched_at DESC);
CREATE INDEX IF NOT EXISTS hr_hdx_reports_published_at_idx
    ON humanitarian_reports.hdx_reports (published_at DESC);
CREATE INDEX IF NOT EXISTS hr_hdx_reports_posted_at_idx
    ON humanitarian_reports.hdx_reports (posted_at DESC)
    WHERE posted_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS hr_hdx_reports_api_payload_gin_idx
    ON humanitarian_reports.hdx_reports USING gin (api_payload);

-- 3. Grant DML privileges to dedicated reports app user
GRANT SELECT, INSERT, UPDATE ON TABLE humanitarian_reports.hdx_reports TO observer_reports_app;
GRANT USAGE, SELECT ON SEQUENCE humanitarian_reports.hdx_reports_id_seq TO observer_reports_app;
