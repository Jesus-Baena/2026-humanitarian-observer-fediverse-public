# Testing Scripts

## clear-mastodon-posts.sh — Delete all posts from the testing instance

Use this between test runs to start fresh.

## Database migrations for Python bot

Main bot database:

```bash
psql -h storage_postgres -U postgres -d humanitarian_observer \
  -f scripts/migrations/002_add_sources_and_executions.sql
```

Dedicated Reports schema (in reliefweb database):

```bash
psql -h storage_postgres -U postgres -d reliefweb \
  -f scripts/migrations/003_create_reports_articles_db.sql
```

After migrations, set bot runtime variables in `bot/.env`:
- `REPORTS_DB_HOST`
- `REPORTS_DB_PORT`
- `REPORTS_DB_NAME`
- `REPORTS_DB_USER`
- `REPORTS_DB_PASSWORD`
- `REPORTS_DB_SCHEMA`
- `MASTODON_REPORTS_TOKEN`

### Quickest method (server-side, SSH)

```bash
ssh <user>@<swarm-node> 'sudo docker exec $(sudo docker ps -q -f name=social_web) bash -c "
  export SECRET_KEY_BASE=$(cat /run/secrets/MASTODON_SECRET_KEY_BASE)
  export OTP_SECRET=$(cat /run/secrets/MASTODON_OTP_SECRET)
  export DB_PASS=$(cat /run/secrets/MASTODON_DB_PASSWORD)
  export ACTIVE_RECORD_ENCRYPTION_PRIMARY_KEY=$(cat /run/secrets/MASTODON_AR_PRIMARY_KEY)
  export ACTIVE_RECORD_ENCRYPTION_DETERMINISTIC_KEY=$(cat /run/secrets/MASTODON_AR_DETERMINISTIC_KEY)
  export ACTIVE_RECORD_ENCRYPTION_KEY_DERIVATION_SALT=$(cat /run/secrets/MASTODON_AR_KEY_DERIVATION_SALT)
  export VAPID_PRIVATE_KEY=$(cat /run/secrets/MASTODON_VAPID_PRIVATE_KEY)
  export VAPID_PUBLIC_KEY=$(cat /run/secrets/MASTODON_VAPID_PUBLIC_KEY)
  RAILS_ENV=production bundle exec rails runner \"count = Status.where(account: Account.local).count; Status.where(account: Account.local).destroy_all; puts \\\"Deleted #{count} statuses.\\\"\"
"'
```

**Notes:**
- Find the node hosting `social_web` with `docker service ps social_web` on a manager.
- Swarm secrets are mounted at `/run/secrets/` but are **not** auto-exported into `docker exec` sessions — all eight must be set explicitly, or Rails refuses to boot.
- Deletes statuses from **all local accounts** (`@press`, `@news`, `@admin`, etc.).

### API-based method (no SSH)

Deletes only the accounts whose tokens you provide. Slower (paginated, ~1 s/page).

```bash
export PRESS_TOKEN="<MASTODON_PRESS_TOKEN from bot .env>"
export NEWS_TOKEN="<MASTODON_NEWS_TOKEN from bot .env>"
bash scripts/clear-mastodon-posts.sh
```
