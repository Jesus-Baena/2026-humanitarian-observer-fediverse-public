import { useRuntimeConfig } from '#imports'

interface ApplicationSummary {
  id: number
  name: string
  contact_email: string
  mastodon_handle?: string | null
  motivation: string
}

/**
 * Notify admins by email that a new moderator application arrived.
 * Best-effort: never throws, no-ops when Resend is not configured so that
 * application submission always succeeds.
 */
export async function notifyNewApplication(app: ApplicationSummary): Promise<void> {
  const config = useRuntimeConfig()
  const apiKey = config.resendApiKey as string | undefined
  const to = config.adminNotifyEmail as string | undefined

  if (!apiKey || !to) {
    console.log('[email] Resend not configured — skipping new-application notice')
    return
  }

  const reviewUrl = `${config.public.siteUrl}/governance/applications`
  const handle = app.mastodon_handle ? `\nMastodon: ${app.mastodon_handle}` : ''

  try {
    const res = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${apiKey}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        from: config.emailFrom,
        to,
        subject: `New moderator application — ${app.name.replace(/[\r\n]+/g, ' ').slice(0, 120)}`,
        text: `A new moderator application was submitted.\n\n`
          + `Name: ${app.name}\nEmail: ${app.contact_email}${handle}\n\n`
          + `Motivation:\n${app.motivation}\n\n`
          + `Review it: ${reviewUrl}`,
      }),
    })

    if (!res.ok) {
      const body = await res.text().catch(() => res.statusText)
      console.error(`[email] Resend responded ${res.status}: ${body}`)
    }
  } catch (err) {
    console.error('[email] Failed to send new-application notice:', err)
  }
}
