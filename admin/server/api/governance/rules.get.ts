export default defineEventHandler(async () => {
  const config = useRuntimeConfig()
  const response = await fetch(`${config.mastodonBaseUrl}/api/v1/instance/rules`)
  if (!response.ok) throw createError({ statusCode: response.status, message: 'Failed to fetch rules' })
  const rules = await response.json()
  return { rules }
})
