-- ============================================================
-- Migration: 001 – Create humanitarian_observer database
-- Target:    Postgres service `storage_postgres` (port 5432)
--
-- IMPORTANT: CREATE DATABASE cannot run inside a transaction block.
-- Run this migration in two separate steps using psql:
--
--   STEP 1 – run from the 'postgres' system database (autocommit, no transaction):
--     psql -h storage_postgres -U postgres -d postgres \
--       -c "CREATE DATABASE humanitarian_observer ENCODING 'UTF8' LC_COLLATE 'en_US.UTF-8' LC_CTYPE 'en_US.UTF-8' TEMPLATE template0;"
--     (the role is created automatically by Step 2 if it does not already exist)
--
--   STEP 2 – run the rest of this file connected to the new database:
--     psql -h storage_postgres -U postgres -d humanitarian_observer \
--       -f 001_create_humanitarian_observer_db.sql
--
-- If running interactively, connect to humanitarian_observer first:
--   \c humanitarian_observer
-- then paste from the "STEP 2 START" marker below.
-- ============================================================

-- ====================================================
-- STEP 2 START — run connected to humanitarian_observer
-- ====================================================

-- 1. Ensure the application role exists (idempotent; safe to re-run)
--    If you already created it in Step 1, this is a no-op.
DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'observer_app') THEN
    CREATE ROLE observer_app WITH LOGIN;  -- then set a password interactively: \password observer_app
  END IF;
END$$;

-- Grant connect / usage
GRANT CONNECT ON DATABASE humanitarian_observer TO observer_app;

CREATE SCHEMA IF NOT EXISTS public;
GRANT USAGE  ON SCHEMA public TO observer_app;
GRANT CREATE ON SCHEMA public TO observer_app;   -- lets the app role create sequences if required

-- 2. Core articles table
--    - guid:         canonical deduplicate key (RSS guid / URL / API id)
--    - body:         full untruncated RSS/API body text, HTML-stripped
--    - body_length:  computed and stored – ready for downstream length-based filtering
--    - mastodon_*:   traceability: which account posted, what URL, when
CREATE TABLE IF NOT EXISTS articles (
    id               BIGSERIAL    PRIMARY KEY,
    guid             TEXT         NOT NULL,
    title            TEXT,
    link             TEXT         NOT NULL,
    source_name      TEXT         NOT NULL,          -- e.g. "UN News", "MSF", "OCHA"
    source_feed      TEXT,                           -- RSS URL or "reliefweb-api"
    body             TEXT,                           -- full body text (no truncation)
    body_length      INTEGER      GENERATED ALWAYS AS (LENGTH(body)) STORED,
    image_url        TEXT,
    published_at     TIMESTAMPTZ,
    fetched_at       TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    mastodon_account TEXT,                           -- "@news@humanitarian.observer"
    mastodon_url     TEXT,                           -- full URL of Mastodon status
    posted_at        TIMESTAMPTZ                     -- NULL until successfully posted
);

-- Deduplication: unique constraint on guid (case-sensitive)
CREATE UNIQUE INDEX IF NOT EXISTS articles_guid_idx         ON articles (guid);

-- Query efficiency indexes
CREATE INDEX IF NOT EXISTS articles_source_name_idx         ON articles (source_name);
CREATE INDEX IF NOT EXISTS articles_fetched_at_idx          ON articles (fetched_at DESC);
CREATE INDEX IF NOT EXISTS articles_published_at_idx        ON articles (published_at DESC);
CREATE INDEX IF NOT EXISTS articles_posted_at_idx           ON articles (posted_at DESC)
    WHERE posted_at IS NOT NULL;

-- Full-text search index for future downstream use
CREATE INDEX IF NOT EXISTS articles_body_search_idx
    ON articles USING gin(to_tsvector('english', COALESCE(title, '') || ' ' || COALESCE(body, '')));

-- 3. Grant DML privileges to the application user
GRANT SELECT, INSERT, UPDATE ON TABLE articles          TO observer_app;
GRANT USAGE, SELECT          ON SEQUENCE articles_id_seq TO observer_app;

-- ============================================================
-- Connection settings for the bot:
--   Credential type:  Postgres
--   Host:             storage_postgres   (Docker service name on storage-internal network)
--   Port:             5432
--   Database:         humanitarian_observer
--   User:             observer_app
--   Password:         (set with \password; store in your secret manager)
--   SSL:              disabled (internal overlay network)
-- ============================================================
