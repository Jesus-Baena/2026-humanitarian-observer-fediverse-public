import { hasRole, type PortalRole } from '../utils/auth'

const SAFE_METHODS = new Set(['GET', 'HEAD', 'OPTIONS'])

// Routes that need more than the baseline moderator tier.
const ADMIN_PREFIXES = ['/api/governance/approvals', '/api/applications']

export default defineEventHandler(async (event) => {
  const url = getRequestURL(event)
  const path = url.pathname
  if (!path.startsWith('/api/')) return

  // CSRF defence in depth: browsers send Origin on cross-site writes.
  if (!SAFE_METHODS.has(event.method)) {
    const origin = getHeader(event, 'origin')
    if (origin) {
      const allowed = new Set([
        getRequestHost(event, { xForwardedHost: true }),
        new URL(useRuntimeConfig(event).public.siteUrl as string).host,
      ])
      let originHost = ''
      try { originHost = new URL(origin).host } catch { /* malformed → rejected below */ }
      if (!allowed.has(originHost)) {
        throw createError({ statusCode: 403, message: 'Cross-origin request rejected' })
      }
    }
  }

  // Public: OAuth flow, the session endpoint, and application submissions.
  if (path.startsWith('/api/auth/') || path.startsWith('/api/_auth/')) return
  if (path === '/api/applications' && event.method === 'POST') return

  const session = await getUserSession(event)
  const user = session?.user as { role?: PortalRole } | undefined
  if (!user) {
    throw createError({ statusCode: 401, message: 'Unauthorized' })
  }

  const required: PortalRole = ADMIN_PREFIXES.some(p => path === p || path.startsWith(p + '/'))
    ? 'admin'
    : 'moderator'
  if (!hasRole(user.role, required)) {
    throw createError({ statusCode: 403, message: 'Insufficient role' })
  }
})
