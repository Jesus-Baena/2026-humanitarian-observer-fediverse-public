#!/usr/bin/env python3
"""
Backfill generated_summary / generated_tags for @reports posts that were
published while the analytics pipeline was degraded, and update the live
Mastodon posts to match.

Context: from ~2026-05-07 to 2026-06-29 the bot ran with OLLAMA_MODEL=gemma4:e2b,
a tag that 404'd on every ai_generation call (commit e06b78e). Every report
posted in that window went out with a fallback excerpt summary and empty (or
camp-only) tags. This script regenerates them through the exact same code path
the live pipeline uses (ollama_client.generate_post + inject_camp_tags), so the
result matches "the others".

What it writes (only for affected rows):
  - DB: humanitarian_reports.reports.generated_summary + generated_tags ONLY.
    It does NOT touch mastodon_url / posted_at (unlike update_mastodon_status()).
  - Mastodon: edits the existing post (PUT /statuses/:id) with the re-assembled
    text — same layout publisher.publish() uses, preserving attached media.
    Best-effort + time-bounded: a slow/failed edit is logged (FAIL_FILE) and
    skipped, never blocking the DB backfill. Retry those later with --reedit-ids.

Runs inside the bot container, where REPORTS_DB_*, OLLAMA_*, and the Mastodon
token env vars already exist and Postgres + Ollama are reachable.

Usage:
    python backfill_analytics.py                 # dry run: preview, no writes
    python backfill_analytics.py --apply         # write DB + edit Mastodon posts
    python backfill_analytics.py --apply --no-mastodon          # DB only
    python backfill_analytics.py --reedit-ids 36344,36500       # re-edit posts from stored DB values
"""
import argparse
import logging
import os
import pathlib
import re
import sys
import time

from dotenv import load_dotenv
from mastodon import Mastodon

load_dotenv()

# The live container maps swarm secrets (/run/secrets/*) into env vars via its
# entrypoint, which `docker exec` bypasses. Backfill the few we need from the
# secret files when the env var is absent, so the script is self-contained.
_SECRET_FILES = {
    "REPORTS_DB_PASSWORD": "/run/secrets/HUMANOBS_BOT_REPORTS_DB_PASSWORD",
    "HUMANOBS_BOT_REPORTS_TOKEN": "/run/secrets/HUMANOBS_BOT_REPORTS_TOKEN",
}
for _env_name, _path in _SECRET_FILES.items():
    if not os.environ.get(_env_name):
        _p = pathlib.Path(_path)
        if _p.exists():
            os.environ[_env_name] = _p.read_text().strip()

import publisher
import reports_db
from fetchers.og_extractor import extract_og_tags
from ollama_client import generate_post, inject_camp_tags

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
log = logging.getLogger("backfill")

TABLE = "humanitarian_reports.reports"
REPORTS_ACCOUNT = "@reports@humanitarian.observer"
REPORTS_EMOJI = os.environ.get("REPORTS_EMOJI", "📋")  # @reports source emoji (seed_sources.py)
MASTODON_TIMEOUT = int(os.environ.get("BACKFILL_MASTODON_TIMEOUT", 30))  # seconds per request
EDIT_PAUSE = float(os.environ.get("BACKFILL_EDIT_PAUSE", 0.3))  # gentle pacing between edits
FAIL_FILE = os.environ.get("BACKFILL_FAIL_FILE", "/app/backfill_edit_failures.log")

SELECT_SQL = f"""
    SELECT id, guid, title, body, link, mastodon_url
    FROM {TABLE}
    WHERE posted_at >= %(since)s::timestamptz
      AND (generated_tags IS NULL OR btrim(generated_tags) = '')
    ORDER BY posted_at ASC
    {{limit_clause}}
"""

UPDATE_SQL = f"""
    UPDATE {TABLE}
    SET generated_summary = %(summary)s,
        generated_tags    = %(tags)s
    WHERE id = %(id)s
"""

_masto_client = None


def _reports_client() -> Mastodon:
    """Dedicated client. Sets request_timeout so a genuinely stuck network
    request fails fast, while ratelimit_method='wait' lets the library sleep the
    correct amount through Mastodon's ~5-min rate-limit windows (editing 500+
    posts WILL get rate-limited; 'wait' handles it, just slowly)."""
    global _masto_client
    if _masto_client is None:
        token = (
            os.environ.get("MASTODON_REPORTS_TOKEN")
            or os.environ.get("HUMANOBS_BOT_REPORTS_TOKEN")
            or ""
        ).strip()
        if not token:
            raise KeyError("Missing reports Mastodon token (MASTODON_REPORTS_TOKEN / HUMANOBS_BOT_REPORTS_TOKEN)")
        base_url = os.environ.get("MASTODON_BASE_URL", "https://humanitarian.observer")
        _masto_client = Mastodon(
            access_token=token,
            api_base_url=base_url,
            request_timeout=MASTODON_TIMEOUT,
            ratelimit_method="wait",
        )
    return _masto_client


def _status_id_from_url(url: str) -> str | None:
    """Mastodon status URLs end in the numeric status id."""
    m = re.search(r"/(\d+)/?$", url or "")
    return m.group(1) if m else None


def regenerate(title: str, body: str, link: str) -> tuple[str, str]:
    """Mirror main.py: prefer OG description, fall back to body/title, then
    generate summary + tags and inject camp tags."""
    og_description, _og_image = extract_og_tags(link) if link else ("", "")
    content = og_description or body or title or ""
    summary, tags = generate_post(title, content)
    tags = inject_camp_tags(f"{title} {content}", tags)
    return summary, tags


def assembled_post_text(title: str, summary: str, link: str, tags: str) -> str:
    """Reassemble the status exactly like publisher.publish()."""
    budget = publisher.calculate_summary_budget(REPORTS_EMOJI, title, tags)
    final_summary = publisher.trim_summary(summary, budget)
    return publisher._assemble_status_text(REPORTS_EMOJI, title, final_summary, link, tags)


def edit_mastodon(mastodon_url: str, text: str) -> None:
    """Edit the existing Mastodon post, preserving attached media. Retries once
    on rate-limit; raises on persistent failure so the caller can record it."""
    status_id = _status_id_from_url(mastodon_url)
    if not status_id:
        raise ValueError(f"Could not parse status id from {mastodon_url!r}")
    client = _reports_client()
    last_exc = None
    for attempt in range(2):
        try:
            existing = client.status(status_id)
            media_ids = [m["id"] for m in existing.get("media_attachments", [])] or None
            client.status_update(status_id, status=text, media_ids=media_ids)
            return
        except Exception as exc:  # noqa: BLE001 — best-effort; classify by name
            last_exc = exc
            if "ratelimit" in type(exc).__name__.lower():
                time.sleep(30)
                continue
            raise
    raise last_exc


def _record_failure(id_: int) -> None:
    try:
        with open(FAIL_FILE, "a") as fh:
            fh.write(f"{id_}\n")
    except Exception:
        pass


def run(since: str, apply: bool, edit_posts: bool, limit: int | None) -> None:
    conn = reports_db._connect()
    try:
        limit_clause = f"LIMIT {int(limit)}" if limit else ""
        with conn.cursor() as cur:
            cur.execute(SELECT_SQL.format(limit_clause=limit_clause), {"since": since})
            rows = cur.fetchall()
        log.info("%d affected row(s) since %s", len(rows), since)

        db_ok = mast_ok = mast_fail = failed = 0
        for id_, guid, title, body, link, mastodon_url in rows:
            try:
                summary, tags = regenerate(title or "", body or "", link or "")
            except Exception:
                failed += 1
                log.exception("  id=%s regeneration failed: %s", id_, title)
                continue
            if not summary and not tags:
                log.warning("  id=%s empty result, skipping: %s", id_, title)
                failed += 1
                continue

            text = assembled_post_text(title or "", summary, link or "", tags)
            log.info("  id=%s tags=%s", id_, tags)

            if not apply:
                db_ok += 1
                continue

            # DB write first (the analytics fix); commit before the best-effort edit.
            with conn.cursor() as cur:
                cur.execute(UPDATE_SQL, {"summary": summary, "tags": tags, "id": id_})
            conn.commit()
            db_ok += 1

            if edit_posts:
                if not mastodon_url:
                    log.warning("    id=%s no mastodon_url, post not edited", id_)
                    continue
                try:
                    edit_mastodon(mastodon_url, text)
                    mast_ok += 1
                except Exception as exc:  # noqa: BLE001
                    mast_fail += 1
                    _record_failure(id_)
                    log.warning("    id=%s post edit failed (recorded): %s", id_, exc)
                time.sleep(EDIT_PAUSE)

        log.info(
            "done: %d DB row(s)%s, %d post(s) edited, %d edit failures, %d row failures",
            db_ok, "" if apply else " (DRY RUN, not written)", mast_ok, mast_fail, failed,
        )
    finally:
        conn.close()


def reedit(ids: list[int]) -> None:
    """Re-edit specific posts using the values already stored in the DB (no
    Ollama). Use for stragglers whose DB row is done but the post edit failed."""
    conn = reports_db._connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT id, title, link, mastodon_url, generated_summary, generated_tags "
                f"FROM {TABLE} WHERE id = ANY(%s)",
                (ids,),
            )
            rows = cur.fetchall()
    finally:
        conn.close()

    ok = fail = 0
    for id_, title, link, mastodon_url, summary, tags in rows:
        if not mastodon_url:
            log.warning("  id=%s no mastodon_url", id_)
            fail += 1
            continue
        text = assembled_post_text(title or "", summary or "", link or "", tags or "")
        try:
            edit_mastodon(mastodon_url, text)
            ok += 1
            log.info("  id=%s re-edited %s", id_, mastodon_url)
        except Exception as exc:  # noqa: BLE001
            fail += 1
            log.warning("  id=%s re-edit failed: %s", id_, exc)
        time.sleep(EDIT_PAUSE)
    log.info("reedit done: %d edited, %d failed", ok, fail)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    p.add_argument("--since", default="2026-06-20", help="posted_at lower bound (YYYY-MM-DD)")
    p.add_argument("--no-mastodon", action="store_true", help="DB only; do not edit Mastodon posts")
    p.add_argument("--limit", type=int, default=None, help="process at most N rows (sampling)")
    p.add_argument("--reedit-ids", default=None, help="comma-separated ids: re-edit posts from stored DB values")
    args = p.parse_args()

    log.info("OLLAMA_MODEL=%s OLLAMA_URL=%s", os.environ.get("OLLAMA_MODEL"), os.environ.get("OLLAMA_URL"))

    if args.reedit_ids:
        ids = [int(x) for x in args.reedit_ids.split(",") if x.strip()]
        reedit(ids)
        return

    run(args.since, args.apply, edit_posts=not args.no_mastodon, limit=args.limit)
    if not args.apply:
        log.info("Dry run complete. Re-run with --apply to write DB + edit posts.")


if __name__ == "__main__":
    sys.exit(main())
