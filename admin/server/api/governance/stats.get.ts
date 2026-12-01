export default defineEventHandler(async () => {
  const [instance, pendingAccounts, openReports] = await Promise.allSettled([
    mastodonFetch<{ usage: { users: { active_month: number; active_halfyear: number } } }>('/api/v2/instance'),
    mastodonFetch<unknown[]>('/api/v1/admin/accounts?status=pending&limit=80'),
    mastodonFetch<unknown[]>('/api/v1/admin/reports?resolved=false&limit=80'),
  ])

  return {
    activeUsersMonth: instance.status === 'fulfilled' ? instance.value.usage?.users?.active_month ?? null : null,
    activeUsersHalfYear: instance.status === 'fulfilled' ? instance.value.usage?.users?.active_halfyear ?? null : null,
    pendingApprovals: pendingAccounts.status === 'fulfilled' ? pendingAccounts.value.length : null,
    openReports: openReports.status === 'fulfilled' ? openReports.value.length : null,
  }
})
