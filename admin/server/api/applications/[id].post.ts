import { getDb } from '../../db/index'

export default defineEventHandler(async (event) => {
  const reviewer = await requireRole(event, 'admin')

  const id = getRouterParam(event, 'id') ?? ''
  if (!/^\d+$/.test(id)) {
    throw createError({ statusCode: 400, message: 'Invalid application id' })
  }

  const body = await readBody(event).catch(() => null) as { action?: unknown; notes?: unknown } | null
  const action = body?.action
  if (action !== 'approve' && action !== 'reject') {
    throw createError({ statusCode: 400, message: 'action must be approve or reject' })
  }
  const notes = typeof body?.notes === 'string' ? body.notes.trim().slice(0, 2000) : ''

  const db = getDb()
  // Only pending applications can be decided; a decision is final.
  const result = await db.execute({
    sql: `UPDATE moderator_applications
          SET status = ?, review_notes = ?, reviewed_by = ?, reviewed_at = datetime('now')
          WHERE id = ? AND status = 'pending'
          RETURNING *`,
    args: [action === 'approve' ? 'approved' : 'rejected', notes || null, reviewer.username ?? 'unknown', Number(id)],
  })

  if (!result.rows.length) {
    const exists = await db.execute({ sql: `SELECT 1 FROM moderator_applications WHERE id = ?`, args: [Number(id)] })
    throw exists.rows.length
      ? createError({ statusCode: 409, message: 'Application has already been reviewed' })
      : createError({ statusCode: 404, message: 'Application not found' })
  }

  return { application: result.rows[0] }
})
