import { getDb } from '../../../db/index'

export default defineEventHandler(async (event) => {
  const id = getRouterParam(event, 'id')
  const body = await readBody(event) as { text: string }

  if (!body.text?.trim()) throw createError({ statusCode: 400, message: 'text is required' })

  const db = getDb()

  const posResult = await db.execute({
    sql: `SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM meeting_agenda_items WHERE meeting_id = ?`,
    args: [id!],
  })
  const nextPos = posResult.rows[0].next_pos as number

  const result = await db.execute({
    sql: `INSERT INTO meeting_agenda_items (meeting_id, position, text) VALUES (?, ?, ?) RETURNING *`,
    args: [id!, nextPos, body.text.trim()],
  })

  return { item: result.rows[0] }
})
