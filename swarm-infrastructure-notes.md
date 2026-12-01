# humanitarian.observer — Swarm Infrastructure Notes

This document describes what the `2025-swarm-infrastructure-deployment` repo needs to support for the humanitarian.observer project.

## Network

The Mastodon stack requires an overlay network accessible to all its services:

```bash
docker network create --driver overlay --attachable mastodon-net
```

This network must also be reachable by the reverse proxy service for ingress routing.

## Volumes

| Volume | Service | Purpose |
|--------|---------|---------|
| `mastodon_postgres` | postgres | Database persistence |
| `mastodon_redis` | redis | Cache persistence |
| `mastodon_public_system` | mastodon-web, mastodon-sidekiq | User uploads, media cache |

## Reverse Proxy Configuration

### Phase 1: Full pass-through to Mastodon

All traffic to `humanitarian.observer` routes to `mastodon-web:3000`.

```
humanitarian.observer/* → mastodon-web:3000
```

### Phase 2: Path-based split (Nuxt + Mastodon)

| Path Pattern | Target | Container |
|--------------|--------|-----------|
| `/`, `/about`, `/apply`, `/governance` | Nuxt | `nuxt-frontend:3000` |
| `/api/*` | Mastodon API | `mastodon-web:3000` |
| `/oauth/*`, `/auth/*` | Mastodon Auth | `mastodon-web:3000` |
| `/.well-known/*` | Mastodon Federation | `mastodon-web:3000` |
| `/@*` | Mastodon Profiles | `mastodon-web:3000` |
| `/admin/*` | Mastodon Admin | `mastodon-web:3000` |
| `/streaming/*` | Mastodon Streaming | `mastodon-streaming:4000` |
| `/*` (fallback) | Mastodon | `mastodon-web:3000` |

**Important:** The proxy must forward these headers for Mastodon to function correctly:
- `X-Forwarded-For`
- `X-Forwarded-Proto` (must be `https`)
- `Host`

Mastodon will reject requests or generate wrong URLs if `X-Forwarded-Proto` is missing.

## TLS

- Terminate TLS at the reverse proxy
- Mastodon containers run on HTTP internally (port 3000/4000)
- Ensure certificate covers `humanitarian.observer` (no subdomains needed for Phase 1)

## Backup Strategy

```bash
# Daily database dump (add to cron or Swarm scheduled task)
docker exec $(docker ps -q -f name=mastodon_postgres) \
  pg_dump -U mastodon mastodon_production | gzip > /backups/mastodon_$(date +%Y%m%d).sql.gz

# Media files: sync mastodon_public_system volume to backup destination
# If using S3: backups handled by bucket versioning
```

## Monitoring Endpoints

| Check | URL | Expected |
|-------|-----|----------|
| Web alive | `https://humanitarian.observer/api/v1/instance` | HTTP 200 + JSON |
| Streaming alive | `wss://humanitarian.observer/api/v1/streaming` | WebSocket upgrade |
| Federation | `https://humanitarian.observer/.well-known/webfinger?resource=acct:admin@humanitarian.observer` | HTTP 200 + JSON |
