-- ============================================================
-- Migration: 002 – Add sources, executions tables; extend articles
-- Target:    Postgres service `storage_postgres`, database: humanitarian_observer
--
-- Run connected to humanitarian_observer:
--   psql -h storage_postgres -U postgres -d humanitarian_observer \
--     -f 002_add_sources_and_executions.sql
-- ============================================================

-- 1. Extend articles with AI-generated columns
--    (referenced by bot/publisher.py → db.update_mastodon_status)
ALTER TABLE articles ADD COLUMN IF NOT EXISTS generated_summary TEXT;
ALTER TABLE articles ADD COLUMN IF NOT EXISTS generated_tags    TEXT;

-- 2. Sources table: registry of all 13 news feed sources
CREATE TABLE IF NOT EXISTS sources (
    id               SERIAL       PRIMARY KEY,
    name             TEXT         NOT NULL,
    url              TEXT,                          -- RSS feed URL; NULL for API-based sources (MSF)
    type             TEXT         NOT NULL DEFAULT 'rss',  -- 'rss' | 'api' | 'reliefweb-reports'
    mastodon_account TEXT         NOT NULL,         -- '@news@humanitarian.observer' or '@press@...'
    emoji            TEXT         NOT NULL DEFAULT '📰',
    active           BOOLEAN      NOT NULL DEFAULT true,
    last_fetched_at  TIMESTAMPTZ                    -- NULL = never fetched (ORDER BY ASC NULLS FIRST)
);

-- Unique constraint on name enables idempotent seed (ON CONFLICT DO NOTHING)
CREATE UNIQUE INDEX IF NOT EXISTS sources_name_idx ON sources (name);

-- 3. Executions table: per-stage audit log for every pipeline run
--    Gives full observability into fetch / AI generation / posting outcomes
CREATE TABLE IF NOT EXISTS executions (
    id            BIGSERIAL    PRIMARY KEY,
    source_id     INTEGER      REFERENCES sources  (id) ON DELETE SET NULL,
    article_id    BIGINT       REFERENCES articles (id) ON DELETE SET NULL,
    stage         TEXT         NOT NULL,   -- 'fetch' | 'ai_generation' | 'mastodon_publish'
    status        TEXT         NOT NULL,   -- 'success' | 'failed' | 'timeout'
    error_message TEXT,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS executions_source_id_idx  ON executions (source_id);
CREATE INDEX IF NOT EXISTS executions_article_id_idx ON executions (article_id);
CREATE INDEX IF NOT EXISTS executions_status_idx     ON executions (status);
CREATE INDEX IF NOT EXISTS executions_created_at_idx ON executions (created_at DESC);

-- 4. Grant DML to application user
GRANT SELECT, INSERT, UPDATE ON TABLE sources               TO observer_app;
GRANT USAGE, SELECT          ON SEQUENCE sources_id_seq     TO observer_app;
GRANT SELECT, INSERT         ON TABLE executions            TO observer_app;
GRANT USAGE, SELECT          ON SEQUENCE executions_id_seq  TO observer_app;
