import { getDb } from '../../db/index'

export default defineEventHandler(async (event) => {
  const body = await readBody(event) as { title: string; scheduledAt: string; agendaItems?: string[] }

  if (!body.title?.trim()) throw createError({ statusCode: 400, message: 'Title is required' })
  if (!body.scheduledAt) throw createError({ statusCode: 400, message: 'scheduledAt is required' })

  const db = getDb()
  const result = await db.execute({
    sql: `INSERT INTO governance_meetings (title, scheduled_at) VALUES (?, ?) RETURNING *`,
    args: [body.title.trim(), body.scheduledAt],
  })

  const meeting = result.rows[0]
  const meetingId = meeting.id as number

  if (body.agendaItems?.length) {
    for (let i = 0; i < body.agendaItems.length; i++) {
      const text = body.agendaItems[i]?.trim()
      if (text) {
        await db.execute({
          sql: `INSERT INTO meeting_agenda_items (meeting_id, position, text) VALUES (?, ?, ?)`,
          args: [meetingId, i, text],
        })
      }
    }
  }

  return { meeting }
})
