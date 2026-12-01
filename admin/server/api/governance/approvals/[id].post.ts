export default defineEventHandler(async (event) => {
  const reviewer = await requireRole(event, 'admin')

  const id = getRouterParam(event, 'id') ?? ''
  if (!/^\d+$/.test(id)) {
    throw createError({ statusCode: 400, message: 'Invalid account id' })
  }

  const body = await readBody(event).catch(() => null) as { action?: unknown } | null
  const action = body?.action
  if (action !== 'approve' && action !== 'reject') {
    throw createError({ statusCode: 400, message: 'action must be approve or reject' })
  }

  await mastodonFetch(`/api/v1/admin/accounts/${id}/${action}`, { method: 'POST' })
  console.log(`[approvals] @${reviewer.username} ${action}d account ${id}`)

  return { ok: true }
})
