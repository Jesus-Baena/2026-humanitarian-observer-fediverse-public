-- ============================================================
-- Migration: 003 - Create dedicated Reports schema in reliefweb database
-- Target:    Postgres service `storage_postgres` (port 5432)
--
-- Run connected to reliefweb:
--   psql -h storage_postgres -U postgres -d reliefweb \
--     -f 003_create_reports_articles_db.sql
-- ============================================================

-- 1. Ensure the dedicated Reports app role exists
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'observer_reports_app') THEN
    CREATE ROLE observer_reports_app WITH LOGIN;  -- then set a password interactively: \password observer_reports_app
  END IF;
END$$;

-- 2. Create dedicated schema in existing reliefweb database
GRANT CONNECT ON DATABASE reliefweb TO observer_reports_app;

CREATE SCHEMA IF NOT EXISTS humanitarian_reports;

GRANT USAGE ON SCHEMA humanitarian_reports TO observer_reports_app;
GRANT CREATE ON SCHEMA humanitarian_reports TO observer_reports_app;

-- 3. Dedicated table for @reports pipeline + analytics consumers
CREATE TABLE IF NOT EXISTS humanitarian_reports.reports (
    id               BIGSERIAL    PRIMARY KEY,
    guid             TEXT         NOT NULL,
    title            TEXT,
    link             TEXT         NOT NULL,
    source_name      TEXT         NOT NULL,
    source_feed      TEXT,
    body             TEXT,
    body_length      INTEGER      GENERATED ALWAYS AS (LENGTH(body)) STORED,
    image_url        TEXT,
    published_at     TIMESTAMPTZ,
    fetched_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    mastodon_account TEXT,
    mastodon_url     TEXT,
    posted_at        TIMESTAMPTZ,
    api_payload      JSONB        NOT NULL,
    generated_summary TEXT,
    generated_tags    TEXT
);

-- Dedup + query indexes
CREATE UNIQUE INDEX IF NOT EXISTS hr_reports_guid_idx ON humanitarian_reports.reports (guid);
CREATE INDEX IF NOT EXISTS hr_reports_source_name_idx ON humanitarian_reports.reports (source_name);
CREATE INDEX IF NOT EXISTS hr_reports_fetched_at_idx ON humanitarian_reports.reports (fetched_at DESC);
CREATE INDEX IF NOT EXISTS hr_reports_published_at_idx ON humanitarian_reports.reports (published_at DESC);
CREATE INDEX IF NOT EXISTS hr_reports_posted_at_idx ON humanitarian_reports.reports (posted_at DESC)
    WHERE posted_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS hr_reports_api_payload_gin_idx
    ON humanitarian_reports.reports USING gin (api_payload);

-- 4. Grant DML privileges to dedicated reports app user
GRANT SELECT, INSERT, UPDATE ON TABLE humanitarian_reports.reports TO observer_reports_app;
GRANT USAGE, SELECT ON SEQUENCE humanitarian_reports.reports_id_seq TO observer_reports_app;

-- ============================================================
-- Runtime mapping for bot/.env
--   REPORTS_DB_HOST=storage_postgres
--   REPORTS_DB_PORT=5432
--   REPORTS_DB_NAME=reliefweb
--   REPORTS_DB_USER=observer_reports_app
--   REPORTS_DB_PASSWORD=<the password you set with \password>
--   REPORTS_DB_SCHEMA=humanitarian_reports
-- ============================================================
