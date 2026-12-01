import { getDb } from '../../db/index'
import { notifyNewApplication } from '../../utils/email'

const LIMITS = { name: 120, contactEmail: 254, mastodonHandle: 120, motivation: 4000, experience: 4000 }
const EMAIL_RE = /^[^\s@<>"',;]+@[^\s@<>"',;]+\.[^\s@<>"',;]{2,}$/

/** Trimmed string within `max`, '' when absent; throws 400 on a bad type or overflow. */
function field(body: Record<string, unknown>, key: keyof typeof LIMITS, label: string): string {
  const value = body[key]
  if (value === undefined || value === null) return ''
  if (typeof value !== 'string') {
    throw createError({ statusCode: 400, message: `${label} must be text` })
  }
  const trimmed = value.trim()
  if (trimmed.length > LIMITS[key]) {
    throw createError({ statusCode: 400, message: `${label} is too long (max ${LIMITS[key]} characters)` })
  }
  return trimmed
}

export default defineEventHandler(async (event) => {
  const raw = await readBody(event).catch(() => null)
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) {
    throw createError({ statusCode: 400, message: 'Invalid request body' })
  }
  const body = raw as Record<string, unknown>

  // Honeypot: the form hides this field, so only bots fill it. Pretend success.
  if (typeof body.website === 'string' && body.website.trim() !== '') {
    return { ok: true }
  }

  const name = field(body, 'name', 'Name').replace(/[\r\n]+/g, ' ')
  const contactEmail = field(body, 'contactEmail', 'Contact email')
  const mastodonHandle = field(body, 'mastodonHandle', 'Mastodon handle').replace(/[\r\n]+/g, ' ')
  const motivation = field(body, 'motivation', 'Motivation')
  const experience = field(body, 'experience', 'Experience')

  if (!name) throw createError({ statusCode: 400, message: 'Name is required' })
  if (!EMAIL_RE.test(contactEmail)) {
    throw createError({ statusCode: 400, message: 'A valid contact email is required' })
  }
  if (!motivation) throw createError({ statusCode: 400, message: 'Motivation is required' })

  // Public endpoint: 5 accepted submissions per IP per hour. Counted only
  // after validation so a typo does not lock a real applicant out.
  enforceRateLimit(event, 'apply', 5, 60 * 60 * 1000)

  const db = getDb()
  const result = await db.execute({
    sql: `INSERT INTO moderator_applications
            (name, contact_email, mastodon_handle, motivation, experience)
          VALUES (?, ?, ?, ?, ?)
          RETURNING id`,
    args: [name, contactEmail, mastodonHandle || null, motivation, experience || null],
  })

  // Best-effort admin notification, sent after the response so a slow or
  // failing mail provider never delays or breaks a submission.
  const notice = notifyNewApplication({
    id: Number(result.rows[0]?.id),
    name,
    contact_email: contactEmail,
    mastodon_handle: mastodonHandle || null,
    motivation,
  })
  event.waitUntil(notice)

  return { ok: true }
})
