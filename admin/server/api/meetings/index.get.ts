import { getDb } from '../../db/index'

export default defineEventHandler(async () => {
  const db = getDb()
  const now = new Date().toISOString()

  const upcoming = await db.execute({
    sql: `SELECT * FROM governance_meetings WHERE scheduled_at >= ? AND status = 'scheduled' ORDER BY scheduled_at ASC`,
    args: [now],
  })

  const past = await db.execute({
    sql: `SELECT * FROM governance_meetings WHERE scheduled_at < ? OR status = 'concluded' ORDER BY scheduled_at DESC LIMIT 50`,
    args: [now],
  })

  return {
    upcoming: upcoming.rows,
    past: past.rows,
  }
})
