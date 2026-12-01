import { getDb } from './index'

export async function runMigrations() {
  const db = getDb()

  await db.execute(`
    CREATE TABLE IF NOT EXISTS governance_meetings (
      id           INTEGER PRIMARY KEY AUTOINCREMENT,
      title        TEXT    NOT NULL,
      scheduled_at TEXT    NOT NULL,
      status       TEXT    NOT NULL DEFAULT 'scheduled',
      minutes      TEXT,
      resolution   TEXT,
      created_at   TEXT    NOT NULL DEFAULT (datetime('now')),
      updated_at   TEXT    NOT NULL DEFAULT (datetime('now'))
    )
  `)

  await db.execute(`
    CREATE TABLE IF NOT EXISTS meeting_agenda_items (
      id         INTEGER PRIMARY KEY AUTOINCREMENT,
      meeting_id INTEGER NOT NULL REFERENCES governance_meetings(id) ON DELETE CASCADE,
      position   INTEGER NOT NULL DEFAULT 0,
      text       TEXT    NOT NULL
    )
  `)

  await db.execute(`
    CREATE TABLE IF NOT EXISTS meeting_attendees (
      id         INTEGER PRIMARY KEY AUTOINCREMENT,
      meeting_id INTEGER NOT NULL REFERENCES governance_meetings(id) ON DELETE CASCADE,
      username   TEXT    NOT NULL
    )
  `)

  await db.execute(`
    CREATE TABLE IF NOT EXISTS moderator_applications (
      id              INTEGER PRIMARY KEY AUTOINCREMENT,
      name            TEXT    NOT NULL,
      contact_email   TEXT    NOT NULL,
      mastodon_handle TEXT,
      motivation      TEXT    NOT NULL,
      experience      TEXT,
      status          TEXT    NOT NULL DEFAULT 'pending',
      review_notes    TEXT,
      reviewed_by     TEXT,
      reviewed_at     TEXT,
      created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
    )
  `)
}
