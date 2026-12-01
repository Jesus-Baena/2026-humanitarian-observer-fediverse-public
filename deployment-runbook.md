# Deployment Runbook — Phase 1: Vanilla Baseline

## Prerequisites

- Docker Swarm initialized (see `2025-swarm-infrastructure-deployment`)
- Reverse proxy running (Traefik/Nginx/Caddy) with TLS configured
- DNS: `humanitarian.observer` A/AAAA records pointing to Swarm ingress IP
- SMTP credentials ready (Mailgun, SES, or Postmark recommended)
- Domain registered and SSL certificates provisioned (or auto via Let's Encrypt)

---

## Step 1: Prepare Swarm Resources

```bash
# Create overlay network for all Mastodon services
docker network create --driver overlay --attachable mastodon-net

# Create persistent volumes
docker volume create mastodon_postgres
docker volume create mastodon_redis
docker volume create mastodon_public_system
```

## Step 2: Generate Secrets

```bash
# Run these in a temporary Mastodon container
docker run --rm -it tootsuite/mastodon:v4.3.4 bash

# Inside the container:
RAILS_ENV=production bundle exec rails secret    # → SECRET_KEY_BASE
RAILS_ENV=production bundle exec rails secret    # → OTP_SECRET
RAILS_ENV=production bundle exec rails mastodon:webpush:generate_vapid_key
# → VAPID_PRIVATE_KEY and VAPID_PUBLIC_KEY
```

Store these in Docker secrets or your `.env` file (see `mastodon/.env.production.sample`).

## Step 3: Deploy Database Services

Deploy Postgres and Redis first. Wait for health checks to pass before proceeding.

```bash
docker stack deploy -c mastodon/docker-compose.db.yml mastodon
# Verify:
docker service ls | grep mastodon
```

## Step 4: Initialize Mastodon Database

```bash
# One-time database setup (run on the node hosting social_web)
ssh <user>@<swarm-node> 'sudo docker exec -it $(sudo docker ps -q -f name=social_web) bash -c \
  "RAILS_ENV=production bundle exec rails db:setup"'
```

## Step 5: Deploy Mastodon Application Services

```bash
docker stack deploy -c mastodon/docker-compose.yml mastodon
```

### Verification Checklist

- [ ] `https://humanitarian.observer` loads the Mastodon landing page
- [ ] `https://humanitarian.observer/api/v1/instance` returns valid JSON
- [ ] `https://humanitarian.observer/.well-known/webfinger?resource=acct:admin@humanitarian.observer` resolves
- [ ] Sidekiq dashboard shows queues processing (Admin → Sidekiq)

## Step 6: Post-Deploy Configuration

```bash
# Create owner account (run on the node hosting social_web)
ssh <user>@<swarm-node> 'sudo docker exec $(sudo docker ps -q -f name=social_web) bash -c \
  "RAILS_ENV=production bin/tootctl accounts create admin \
  --email admin@humanitarian.observer \
  --confirmed \
  --role Owner"'
```

Then via the Admin UI (`/admin`):

1. **Site Settings:** Set instance name, description, thumbnail
2. **Server Rules:** Add the 6 rules from `docs/governance.md`
3. **Registration:** Set to "Approval required"
4. **Federation:** Review default federation policy

## Step 7: Test Federation

1. From `humanitarian.observer`, search for `@Mastodon@mastodon.social`
2. Follow the account
3. Post a public status from your admin account
4. Verify the status appears on the federated timeline of a remote instance

## Step 8: Create Bot Accounts

```bash
# SSH to the node hosting social_web to exec tootctl
ssh <user>@<swarm-node> 'sudo docker exec $(sudo docker ps -q -f name=social_web) bash -c "
  for bot in news press reports; do
    RAILS_ENV=production bin/tootctl accounts create \$bot \
      --email \${bot}@humanitarian.observer --confirmed
  done
"'
```

Then for each bot account:
1. Log in via the web UI
2. Go to Preferences → Profile → Check "This is a bot account"
3. Go to Preferences → Development → New Application
4. Scopes: `write:statuses write:media`
5. Save the access token

**Bot account reference:**

| Bot | Email | Purpose |
|-----|-------|--------|
| `@news` | news@humanitarian.observer | General humanitarian news (RSS feeds) |
| `@press` | press@humanitarian.observer | MSF press releases via ReliefWeb API |
| `@reports` | reports@humanitarian.observer | ReliefWeb situation reports |

Store each access token in the bot `.env` file as `MASTODON_NEWS_TOKEN`, `MASTODON_PRESS_TOKEN`, `MASTODON_REPORTS_TOKEN`.

## Step 9: Deploy Python Bot

The bot is deployed as a separate Docker stack (`observer-bot`). See [Bot Delivery Model](#bot-delivery-model) above — the image is built and pushed by GitHub Actions and deployed via `docker service update`. Ensure the bot `.env` file is present on the Swarm node with all required tokens and database credentials.

## Step 10: Onboard Seed Users

1. Send invitation links or approve pending applications
2. Share the onboarding brief (`docs/onboarding-brief.md`)
3. Ask users to set their `Role` custom profile field
4. Monitor for 72 hours — check pipeline stability, federation health, user feedback

---

## Rollback Procedure

If something goes critically wrong:

```bash
# Stop Mastodon stack (preserves data)
docker stack rm mastodon

# Database is on persistent volume — safe
# Fix configuration, redeploy:
docker stack deploy -c mastodon/docker-compose.yml mastodon
```

For database issues:
```bash
# Restore from backup
docker exec -i $(docker ps -q -f name=mastodon_db) \
  pg_restore -U mastodon -d mastodon_production < backup.dump
```

---

## CI/CD for Bot Auto-Deploy

The repository workflow [.github/workflows/build-bot.yml](.github/workflows/build-bot.yml) now performs:

1. Build container image from [bot](bot) and push to GHCR.
2. If build succeeds on `main`, SSH to Swarm manager and run service rollout for `observer-bot_bot` using the exact image digest from that run.
3. On container startup, `seed_sources.py` runs automatically to ensure source rows (including `ReliefWeb Reports`) exist.

### Required GitHub Repository Secrets

- `SWARM_HOST`: manager hostname or IP
- `SWARM_USER`: SSH user on manager
- `SWARM_SSH_PRIVATE_KEY`: private key for deploy user

Fallback names (compatible with portfolio repo pattern):

- `SWARM_MANAGER_HOST` (fallback for `SWARM_HOST`)
- `SWARM_SSH_USER` (fallback for `SWARM_USER`)
- `SWARM_SSH_KEY` (fallback for `SWARM_SSH_PRIVATE_KEY`)

### Deployment Command Used by CI

```bash
sudo docker service update \
  --with-registry-auth \
  --force \
  --image ghcr.io/<owner>/humanitarian-observer-bot@sha256:<digest> \
  observer-bot_bot
```

### Bot Runtime Required Environment

- `RELIEFWEB_APPNAME`: required ReliefWeb appname value for reports API calls.

### Optional Bot UX Flags

- `SUMMARY_BUDGET_MODE=dynamic|fixed`
- `SUMMARY_PROMPT_MODE=extended|standard`
- `LINK_LABEL_MODE=dedicate|off`
- `MEDIA_METADATA_MODE=on|off`

### Post-Deploy Verification

```bash
# Running task
ssh <user>@<host> "sudo docker service ps observer-bot_bot --format '{{.Name}} {{.CurrentState}}' | head -n 1"

# Latest logs
ssh <user>@<host> "sudo docker service logs --since 10m --tail 200 observer-bot_bot"
```

## Playbook: Adding More Bots Later

Use this checklist each time a new bot is added:

1. Create bot code module and fetcher/publisher wiring in [bot](bot).
2. Add dedicated account token secret and DB credentials (if separate storage is needed).
3. Add or update Swarm service definition in the infrastructure repo (`2025-swarm-infrastructure-deployment`) and redeploy.
4. Create a bot-specific CI workflow (or adapt this one) with:
   - bot path filters
   - image name
   - target Swarm service name
5. Run a smoke test cycle and verify:
   - fetch stage
   - dedupe stage
   - post publish target account
   - database inserts
