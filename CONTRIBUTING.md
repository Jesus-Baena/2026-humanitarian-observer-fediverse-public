# Contributing

Thanks for helping. This project is run by volunteers, so small, focused changes get reviewed fastest.

## Ways to help

- **Suggest a source.** Open an issue with the organisation, the feed or API URL, and which account it fits (`@news`, `@press`, `@reports` or `@data`). Sources must be public, relevant to humanitarian response, and allow automated access.
- **Report a bug.** Say what you expected, what happened, and include the log lines or the post URL if there is one.
- **Send a fix.** Open a pull request against `main`. For anything larger than a bug fix, open an issue first so we can agree on the approach.

Security problems go through [SECURITY.md](SECURITY.md), not public issues.

## Setting up

The [README](README.md) covers running both parts locally. You do not need a Mastodon server to run the bot's tests.

## Before you open a pull request

- **Bot:** `cd bot && pytest` passes, and new behaviour has a test.
- **Dashboard:** `cd admin && npm run build` succeeds.
- **No secrets or infrastructure details.** No tokens, passwords, private hostnames or IP addresses, in code, comments, tests or fixtures. Configuration comes from environment variables, with placeholders in `.env.example`.
- **One concern per pull request,** with a description of what changed and why.

## Adding a source

1. Add an entry to `SOURCES` in [`bot/seed_sources.py`](bot/seed_sources.py). The bot syncs this list to the database on start.
2. Use `type: "rss"` for a feed URL, or `type: "api"` with the organisation's ReliefWeb short name as `url` when it has no working feed.
3. Check the feed returns recent items and that the source's terms allow linking and short summaries. See the [content and attribution policy](docs/CONTENT_POLICY.md).

## Conduct

Participation is covered by the instance's [code of conduct](admin/content/governance-code-of-conduct.md).

## Licence

By contributing you agree that your work is released under the [AGPL-3.0](LICENSE).
