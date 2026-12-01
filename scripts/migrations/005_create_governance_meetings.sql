-- ============================================================
-- Migration: 005 – Governance meetings schema (reference only)
-- NOTE: This schema is auto-created by the admin Nuxt app via
--       server/db/migrations.ts using SQLite on a Docker volume.
--       This file documents the equivalent PostgreSQL schema for
--       operational reference and potential future migration.
-- ============================================================

CREATE TABLE IF NOT EXISTS governance_meetings (
    id           SERIAL       PRIMARY KEY,
    title        TEXT         NOT NULL,
    scheduled_at TIMESTAMPTZ  NOT NULL,
    status       TEXT         NOT NULL DEFAULT 'scheduled',  -- 'scheduled' | 'concluded'
    minutes      TEXT,
    resolution   TEXT,
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS meeting_agenda_items (
    id          SERIAL   PRIMARY KEY,
    meeting_id  INTEGER  NOT NULL REFERENCES governance_meetings(id) ON DELETE CASCADE,
    position    INTEGER  NOT NULL DEFAULT 0,
    text        TEXT     NOT NULL
);

CREATE TABLE IF NOT EXISTS meeting_attendees (
    id          SERIAL   PRIMARY KEY,
    meeting_id  INTEGER  NOT NULL REFERENCES governance_meetings(id) ON DELETE CASCADE,
    username    TEXT     NOT NULL
);
