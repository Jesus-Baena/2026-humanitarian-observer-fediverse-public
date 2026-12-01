import { getDb } from '../../db/index'

export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  const body = await readBody(event) as {
    title?: string
    scheduledAt?: string
    status?: 'scheduled' | 'concluded'
    minutes?: string
    resolution?: string
    attendees?: string[]
  }

  const db = getDb()

  const existing = await db.execute({
    sql: `SELECT id FROM governance_meetings WHERE id = ?`,
    args: [id!],
  })
  if (!existing.rows.length) throw createError({ statusCode: 404, message: 'Meeting not found' })

  const fields: string[] = ['updated_at = datetime(\'now\')']
  const args: (string | number)[] = []

  if (body.title !== undefined) { fields.push('title = ?'); args.push(body.title) }
  if (body.scheduledAt !== undefined) { fields.push('scheduled_at = ?'); args.push(body.scheduledAt) }
  if (body.status !== undefined) { fields.push('status = ?'); args.push(body.status) }
  if (body.minutes !== undefined) { fields.push('minutes = ?'); args.push(body.minutes) }
  if (body.resolution !== undefined) { fields.push('resolution = ?'); args.push(body.resolution) }

  if (fields.length > 1) {
    args.push(id!)
    await db.execute({
      sql: `UPDATE governance_meetings SET ${fields.join(', ')} WHERE id = ?`,
      args,
    })
  }

  if (body.attendees !== undefined) {
    await db.execute({ sql: `DELETE FROM meeting_attendees WHERE meeting_id = ?`, args: [id!] })
    for (const username of body.attendees) {
      const u = username.trim()
      if (u) {
        await db.execute({
          sql: `INSERT INTO meeting_attendees (meeting_id, username) VALUES (?, ?)`,
          args: [id!, u],
        })
      }
    }
  }

  const result = await db.execute({
    sql: `SELECT * FROM governance_meetings WHERE id = ?`,
    args: [id!],
  })

  return { meeting: result.rows[0] }
})
