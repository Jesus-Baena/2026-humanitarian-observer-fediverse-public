export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig(event)
  const query = getQuery(event)
  const code = typeof query.code === 'string' ? query.code : ''
  const state = typeof query.state === 'string' ? query.state : ''
  if (!code || !state) {
    throw createError({ statusCode: 400, message: 'Missing OAuth code or state' })
  }

  // Validate state nonce
  const session = await getUserSession(event)
  if (!session?.oauthState || session.oauthState !== state) {
    throw createError({ statusCode: 400, message: 'Invalid OAuth state' })
  }

  // Exchange code for access token
  const redirectUri = `${config.public.siteUrl}/api/auth/callback`
  const oauthScope = (config.mastodonAuthScope as string) || 'read:accounts'
  const tokenRes = await fetch(`${config.mastodonBaseUrl}/oauth/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      client_id: config.mastodonClientId,
      client_secret: config.mastodonClientSecret,
      redirect_uri: redirectUri,
      grant_type: 'authorization_code',
      code,
      scope: oauthScope,
    }),
  })

  if (!tokenRes.ok) {
    throw createError({ statusCode: 400, message: 'Token exchange failed' })
  }

  const { access_token } = await tokenRes.json() as { access_token: string }

  // Read the account's role to decide portal access
  const accountRes = await fetch(`${config.mastodonBaseUrl}/api/v1/accounts/verify_credentials`, {
    headers: { Authorization: `Bearer ${access_token}` },
  })

  if (!accountRes.ok) {
    throw createError({ statusCode: 401, message: 'Could not verify credentials' })
  }

  const account = await accountRes.json() as {
    id: string
    username: string
    display_name: string
    role?: { name?: string; permissions?: number | string }
  }

  const role = portalRoleFromMastodon(account.role)
  if (!role) {
    await clearUserSession(event)
    throw createError({ statusCode: 403, message: 'Moderator, Admin, or Owner role required' })
  }

  // Replace (not merge) the session: this drops the one-time OAuth state.
  // The Mastodon access token is deliberately not kept — it was only needed
  // to read the role above.
  await replaceUserSession(event, {
    oauthState: undefined,
    user: {
      id: account.id,
      username: account.username,
      displayName: account.display_name,
      role,
    },
    loggedInAt: Date.now(),
  })

  return sendRedirect(event, '/portal')
})
