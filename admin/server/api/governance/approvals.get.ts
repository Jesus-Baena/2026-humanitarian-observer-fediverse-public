interface AdminAccount {
  id: string
  username: string
  created_at: string
  invite_request?: string | null
  account?: { display_name?: string }
}

export default defineEventHandler(async (event) => {
  await requireRole(event, 'admin')
  const raw = await mastodonFetch<AdminAccount[]>('/api/v1/admin/accounts?status=pending&limit=80')

  // The upstream admin objects carry email and IP addresses; return only
  // the fields the review table needs.
  const accounts = raw.map(a => ({
    id: a.id,
    username: a.username,
    display_name: a.account?.display_name ?? '',
    created_at: a.created_at,
    invite_request: a.invite_request ?? null,
  }))
  return { accounts }
})
