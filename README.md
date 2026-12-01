# humanitarian.observer

The software behind [humanitarian.observer](https://humanitarian.observer), a Mastodon instance for people working in and around humanitarian response. It has two parts:

- **`bot/`** — a Python pipeline that collects humanitarian news, press releases, reports and datasets, writes a short summary of each, and posts them to dedicated bot accounts.
- **`admin/`** — a Nuxt dashboard for the instance's volunteer team: moderator applications, sign-up approvals, meetings and governance documents.

Mastodon itself is not in this repository. Both parts talk to a stock Mastodon server through its public API, so they should work with any instance.

## How the bot works

Every 15 minutes the bot picks the four sources it has not visited for longest and, for each one:

1. **Fetches** new items from an RSS feed, the [ReliefWeb API](https://apidoc.reliefweb.int/) or the [HDX API](https://data.humdata.org/).
2. **Stores** them in Postgres, de-duplicated by GUID.
3. **Summarises** each new item with a local [Ollama](https://ollama.com/) model. If the model is unavailable it falls back to an excerpt of the original text.
4. **Posts** to the Mastodon account configured for that source, with a link back to the original.

Items that fail to post are retried on the source's next visit for up to 72 hours. Every stage writes an outcome to an `executions` table, which the dashboard reads.

| Account | Content |
|---|---|
| `@news` | Sector news outlets |
| `@press` | Press releases from humanitarian organisations |
| `@reports` | ReliefWeb reports |
| `@data` | New and updated HDX datasets |

The source list lives in [`bot/seed_sources.py`](bot/seed_sources.py). How we treat other people's content is set out in the [content and attribution policy](docs/CONTENT_POLICY.md).

## Running the bot

You need Postgres, a Mastodon access token for each bot account (scopes `write:statuses` and `write:media`), and optionally an Ollama server.

```bash
# 1. Create the databases and tables (see scripts/README.md for the order)
psql -f scripts/migrations/001_create_humanitarian_observer_db.sql

# 2. Configure
cp bot/.env.example bot/.env      # then fill in the values

# 3. Run
cd bot && docker compose up --build
```

On start the container syncs the source list into the database, then runs the pipeline in a loop.

ReliefWeb asks every API client to identify itself: register your own `RELIEFWEB_APPNAME` rather than reusing ours.

### Optional settings

| Variable | Values | Effect |
|---|---|---|
| `SUMMARY_BUDGET_MODE` | `dynamic` (default), `fixed` | Size the summary to the space left in the post, or use a fixed limit |
| `SUMMARY_PROMPT_MODE` | `extended` (default), `standard` | Three-sentence or two-sentence summary prompt |
| `LINK_LABEL_MODE` | `dedicate` (default), `off` | Show `Read more:` before the link |
| `MEDIA_METADATA_MODE` | `on` (default), `off` | Attach alt text and focus point to images |
| `ARCHIVE_FILES` | `off` (default), `on` | Copy ReliefWeb report attachments to an S3-compatible bucket; needs the `S3_*` variables |

### Tests

```bash
cd bot
pip install -r requirements-dev.txt
pytest
```

## Running the dashboard

The dashboard signs people in with Mastodon OAuth and grants access by Mastodon role: moderators can use meetings and governance pages; admins can also review applications and approve sign-ups.

```bash
cd admin
cp .env.example .env              # then fill in the values
npm install
npm run dev
```

Register an OAuth application on your instance (scope `read:accounts`, redirect URI `<site URL>/api/auth/callback`) and put its credentials in `.env`. The built image only reads `NUXT_`-prefixed variables at runtime, so prefix them when deploying the container (`NUXT_MASTODON_CLIENT_ID`, and so on).

## Repository layout

| Path | Contents |
|---|---|
| `bot/` | Pipeline, fetchers, tests, Dockerfile |
| `admin/` | Nuxt dashboard; governance documents in `admin/content/` |
| `scripts/migrations/` | Postgres schema |
| `docs/` | Content and attribution policy |
| `governance.md`, `onboarding-brief.md` | Instance rules and the welcome note for new members |
| `deployment-runbook.md`, `swarm-infrastructure-notes.md` | How we deploy Mastodon and these services on Docker Swarm |
| `.github/workflows/` | Tests, image builds and deployment |

## Contributing

Bug reports, new sources and fixes are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md). To report a vulnerability, follow [SECURITY.md](SECURITY.md) instead of opening an issue.

## Licence

[GNU Affero General Public License v3.0](LICENSE). If you run a modified version as a network service, you must make your source available to its users.

Content posted by the bots belongs to its original publishers; see the [content and attribution policy](docs/CONTENT_POLICY.md).
