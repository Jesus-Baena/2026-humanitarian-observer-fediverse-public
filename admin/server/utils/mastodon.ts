import { useRuntimeConfig } from '#imports'

/** Call the Mastodon API with the server-side admin token. */
export async function mastodonFetch<T = unknown>(path: string, options: RequestInit = {}): Promise<T> {
  const config = useRuntimeConfig()
  if (!config.mastodonAdminToken) {
    throw createError({ statusCode: 503, message: 'Mastodon admin token is not configured' })
  }

  const response = await fetch(`${config.mastodonBaseUrl}${path}`, {
    ...options,
    headers: {
      'Authorization': `Bearer ${config.mastodonAdminToken}`,
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  if (!response.ok) {
    // Log upstream detail server-side; never relay it to the browser.
    const text = await response.text().catch(() => response.statusText)
    console.error(`[mastodon] ${path} → ${response.status}: ${text.slice(0, 500)}`)
    throw createError({
      statusCode: response.status >= 500 ? 502 : response.status,
      message: 'Mastodon API request failed',
    })
  }

  return response.json() as Promise<T>
}
