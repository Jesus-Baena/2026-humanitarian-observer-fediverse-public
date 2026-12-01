import type { H3Event } from 'h3'

export type PortalRole = 'moderator' | 'admin'

// Mastodon UserRole permission flags (app/models/user_role.rb).
const PERM_ADMINISTRATOR = 0x1
const PERM_MANAGE_REPORTS = 0x10
const PERM_MANAGE_USERS = 0x400

const RANK: Record<PortalRole, number> = { moderator: 1, admin: 2 }

/**
 * Map a Mastodon role to a portal tier, or null when the account has no
 * staff role. Permission bits decide; the stock role names are only a
 * fallback for servers that omit `permissions`. Mastodon serialises the
 * bitmask as a string in recent versions, so it is parsed explicitly —
 * and ordinary members carry non-zero bits (e.g. "invite users"), so
 * "non-zero" must never be treated as staff.
 */
export function portalRoleFromMastodon(
  role: { name?: string; permissions?: number | string } | null | undefined,
): PortalRole | null {
  if (!role) return null
  const raw = role.permissions
  const perms = raw === undefined || raw === null || raw === '' ? Number.NaN : Number(raw)

  if (Number.isFinite(perms)) {
    if (perms & PERM_ADMINISTRATOR) return 'admin'
    if (perms & (PERM_MANAGE_REPORTS | PERM_MANAGE_USERS)) return 'moderator'
    return null
  }

  if (role.name === 'Owner' || role.name === 'Admin') return 'admin'
  if (role.name === 'Moderator') return 'moderator'
  return null
}

export function hasRole(actual: unknown, required: PortalRole): boolean {
  const rank = RANK[actual as PortalRole]
  return rank !== undefined && rank >= RANK[required]
}

/** Throw 401/403 unless the session user holds at least `required`. */
export async function requireRole(event: H3Event, required: PortalRole) {
  const session = await getUserSession(event)
  const user = session?.user as { username?: string; role?: PortalRole } | undefined
  if (!user) throw createError({ statusCode: 401, message: 'Unauthorized' })
  if (!hasRole(user.role, required)) {
    throw createError({ statusCode: 403, message: 'Insufficient role' })
  }
  return user
}
