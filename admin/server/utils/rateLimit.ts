import type { H3Event } from 'h3'

const buckets = new Map<string, number[]>()

/**
 * Fixed-window, in-memory limiter keyed by client IP. Enough for a
 * single-replica service; put a shared store behind it if you scale out.
 */
export function enforceRateLimit(event: H3Event, name: string, max: number, windowMs: number) {
  const ip = getRequestIP(event, { xForwardedFor: true }) ?? 'unknown'
  const key = `${name}:${ip}`
  const now = Date.now()
  const hits = (buckets.get(key) ?? []).filter(t => now - t < windowMs)

  if (hits.length >= max) {
    setResponseHeader(event, 'Retry-After', Math.ceil(windowMs / 1000))
    throw createError({ statusCode: 429, message: 'Too many requests. Please try again later.' })
  }

  hits.push(now)
  buckets.set(key, hits)

  if (buckets.size > 5000) {
    for (const [k, v] of buckets) {
      if (!v.some(t => now - t < windowMs)) buckets.delete(k)
    }
  }
}
