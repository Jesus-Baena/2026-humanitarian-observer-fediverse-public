import { getDb } from '../../db/index'

const STATUSES = ['pending', 'approved', 'rejected']

export default defineEventHandler(async (event) => {
  await requireRole(event, 'admin')
  const { status } = getQuery(event) as { status?: string }
  const db = getDb()

  if (status !== undefined && !STATUSES.includes(String(status))) {
    throw createError({ statusCode: 400, message: 'Unknown status filter' })
  }

  if (status) {
    const result = await db.execute({
      sql: `SELECT * FROM moderator_applications WHERE status = ? ORDER BY created_at DESC`,
      args: [status],
    })
    return { applications: result.rows }
  }

  const result = await db.execute(
    `SELECT * FROM moderator_applications ORDER BY created_at DESC`
  )
  return { applications: result.rows }
})
