import { randomBytes } from 'node:crypto'

export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig(event)
  const state = randomBytes(16).toString('hex')

  // Store state nonce so callback can validate it
  await setUserSession(event, { oauthState: state } as never)

  const redirectUri = `${config.public.siteUrl}/api/auth/callback`
  const oauthScope = (config.mastodonAuthScope as string) || 'read:accounts'
  const params = new URLSearchParams({
    client_id: config.mastodonClientId as string,
    redirect_uri: redirectUri,
    response_type: 'code',
    scope: oauthScope,
    state,
  })

  return sendRedirect(event, `${config.mastodonBaseUrl}/oauth/authorize?${params}`)
})
