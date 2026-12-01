export default defineEventHandler(async () => {
  try {
    const rows = await queryBotDb<{
      stage: string
      successes: string
      failures: string
      last_run: string
    }>(`
      SELECT
        stage,
        COUNT(*) FILTER (WHERE status = 'success') AS successes,
        COUNT(*) FILTER (WHERE status = 'failed')  AS failures,
        MAX(created_at)                             AS last_run
      FROM executions
      WHERE created_at > NOW() - INTERVAL '24 hours'
      GROUP BY stage
      ORDER BY stage
    `)

    return { stages: rows }
  } catch {
    return { stages: [], error: 'Could not connect to bot database' }
  }
})
