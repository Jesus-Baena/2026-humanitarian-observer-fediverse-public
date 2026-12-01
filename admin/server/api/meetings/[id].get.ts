import { getDb } from '../../db/index'

export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  const db = getDb()

  const meetingResult = await db.execute({
    sql: `SELECT * FROM governance_meetings WHERE id = ?`,
    args: [id!],
  })

  if (!meetingResult.rows.length) {
    throw createError({ statusCode: 404, message: 'Meeting not found' })
  }

  const agendaResult = await db.execute({
    sql: `SELECT * FROM meeting_agenda_items WHERE meeting_id = ? ORDER BY position ASC`,
    args: [id!],
  })

  const attendeesResult = await db.execute({
    sql: `SELECT * FROM meeting_attendees WHERE meeting_id = ? ORDER BY id ASC`,
    args: [id!],
  })

  return {
    meeting: meetingResult.rows[0],
    agendaItems: agendaResult.rows,
    attendees: attendeesResult.rows,
  }
})
