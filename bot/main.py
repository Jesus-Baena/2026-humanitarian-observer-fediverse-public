#!/usr/bin/env python3
"""
Humanitarian Observer – pipeline entry point.

Selects the 4 sources with the oldest last_fetched_at, fetches their feeds,
deduplicates via articles.guid, generates AI summaries with Ollama, and posts
to Mastodon. Every stage outcome is written to the executions table.

Publishing works from a queue: every saved-but-unposted article of the source
from the last PUBLISH_RETRY_WINDOW_HOURS, oldest first, at most
PUBLISH_MAX_PER_SOURCE per visit. A publish that fails (e.g. Mastodon down)
is therefore retried on the source's next visit instead of being lost.

Called every 15 minutes from entrypoint.sh.
"""
import logging
import os
import re
import time
import traceback

import httpx
from dotenv import load_dotenv

load_dotenv()

import db
import hdx_db
import reports_db
import storage
from fetchers.og_extractor import extract_og_tags
from fetchers.hdx_fetcher import HdxFetcher
from fetchers.reliefweb_fetcher import ReliefWebFetcher, ReliefWebReportsFetcher
from fetchers.rss_fetcher import RssFetcher
from ollama_client import generate_post, inject_camp_tags
from publisher import calculate_summary_budget, publish

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

_rss = RssFetcher()
_reliefweb = ReliefWebFetcher()
_reliefweb_reports = ReliefWebReportsFetcher()
_hdx = HdxFetcher()

PUBLISH_RETRY_WINDOW_HOURS = int(os.environ.get("PUBLISH_RETRY_WINDOW_HOURS", "72"))
PUBLISH_MAX_PER_SOURCE = int(os.environ.get("PUBLISH_MAX_PER_SOURCE", "10"))


def _fallback_excerpt(text: str, budget: int = 260) -> str:
    """
    Generate fallback excerpt when AI generation fails.
    Budget parameter allows dynamic summary length (default 260 for backward compatibility).
    """
    clean_text = " ".join(text.split()).strip()
    if len(clean_text) <= budget:
        return clean_text

    excerpt = ""
    for match in re.finditer(r"[^.!?]+[.!?](?:[\"')\]]+)?", clean_text):
        sentence = match.group(0).strip()
        candidate = f"{excerpt} {sentence}".strip()
        if len(candidate) <= budget:
            excerpt = candidate
        else:
            break

    if excerpt:
        return excerpt

    return clean_text[:budget].rstrip()


def _fallback_budget(source: dict, article: dict) -> int:
    emoji = source.get("emoji", "📰")
    return calculate_summary_budget(emoji, article["title"], "")


def _archive_report_files(article: dict, image_url: str | None) -> tuple[int, int]:
    """
    Best-effort: copy a report's PDF/map attachments and its image into R2.
    Returns (archived, already_present). Never raises; gated by storage.is_enabled().
    """
    guid = article["guid"]
    report_id = article.get("_id")
    payload = article.get("api_payload") or {}
    files = (payload.get("fields") or {}).get("file") or []
    if isinstance(files, dict):
        files = [files]

    targets: list[tuple[str, str, str | None, str | None]] = []
    for f in files:
        if isinstance(f, dict) and f.get("url"):
            targets.append(("attachment", f["url"], f.get("filename"), f.get("mimetype")))
    if image_url:
        targets.append(("image", image_url, None, None))

    archived = present = 0
    for kind, url, filename, mimetype in targets:
        if reports_db.file_already_archived(guid, url):
            present += 1
            continue
        fname = filename or url.split("?")[0].rsplit("/", 1)[-1] or "file"
        key_name = fname if kind == "attachment" else f"image-{fname}"
        key = storage.object_key("reports", guid, key_name)
        meta = storage.archive_url(url, key, mimetype_hint=mimetype)
        if meta:
            reports_db.save_report_file(
                report_id, guid, kind, url, meta["object_key"],
                fname, meta["mimetype"], meta["size"], meta["sha256"],
            )
            archived += 1
    return archived, present


def _clean(article: dict) -> dict:
    """Postgres text cannot hold NUL bytes; strip them from every string field."""
    return {
        k: v.replace("\x00", "") if isinstance(v, str) else v
        for k, v in article.items()
    }


def _record_post(module, attempts: int = 3, **fields) -> bool:
    """
    Persist a successful publish. The status is already live, so a failure
    here would make the article look unposted and be published again on the
    next visit — retry briefly before giving up.
    """
    for attempt in range(1, attempts + 1):
        try:
            module.update_mastodon_status(**fields)
            return True
        except Exception:
            log.warning(
                "  Could not record post for %s (attempt %d/%d)",
                fields.get("guid"), attempt, attempts, exc_info=True,
            )
            if attempt < attempts:
                time.sleep(2 * attempt)
    return False


def run() -> None:
    sources = db.get_sources_to_fetch(limit=4)
    if not sources:
        log.info("No active sources found.")
        return

    for source in sources:
        log.info("▶ Processing source: %s", source["name"])
        new_guids: set[str] = set()
        is_reports_source = source["type"] == "reliefweb-reports"
        is_hdx_source = source["type"] == "hdx"

        # ── Stage: fetch ──────────────────────────────────────────────────
        try:
            if source["type"] == "api":
                fetcher = _reliefweb
            elif source["type"] == "reliefweb-reports":
                fetcher = _reliefweb_reports
            elif source["type"] == "hdx":
                fetcher = _hdx
            else:
                fetcher = _rss
            raw_articles = fetcher.fetch(source)

            # Save entries one by one: a single malformed entry must not block
            # the rest of the feed (it would fail again on every visit).
            save_errors = 0
            for article in raw_articles:
                try:
                    article = _clean(article)
                    if is_reports_source:
                        is_new, article_id = reports_db.save_article(article)
                    elif is_hdx_source:
                        is_new, article_id = hdx_db.save_article(article)
                    else:
                        is_new, article_id = db.save_article(article)
                    if is_new:
                        new_guids.add(article["guid"])
                except Exception:
                    save_errors += 1
                    log.error(
                        "  Could not save entry %r from %s",
                        article.get("guid"), source["name"], exc_info=True,
                    )

            if save_errors:
                db.log_execution(
                    source["id"], None, "fetch", "partial",
                    f"{save_errors} of {len(raw_articles)} entries could not be saved",
                )
            else:
                db.log_execution(source["id"], None, "fetch", "success")
            log.info("  %d new article(s) from %s", len(new_guids), source["name"])

        except Exception:
            db.log_execution(
                source["id"], None, "fetch", "failed",
                traceback.format_exc()[:2000],
            )
            log.error("  Fetch failed for %s", source["name"], exc_info=True)

        finally:
            # Always update last_fetched_at so the source rotates out of the queue
            try:
                db.update_last_fetched(source["id"])
            except Exception:
                log.error("  Could not update last_fetched_at for %s", source["name"], exc_info=True)

        # ── Publish queue: new articles + earlier failed publishes ────────
        try:
            if is_reports_source:
                queue = reports_db.get_unposted(PUBLISH_RETRY_WINDOW_HOURS, PUBLISH_MAX_PER_SOURCE)
            elif is_hdx_source:
                queue = hdx_db.get_unposted(PUBLISH_RETRY_WINDOW_HOURS, PUBLISH_MAX_PER_SOURCE)
            else:
                queue = db.get_unposted(
                    source["name"], PUBLISH_RETRY_WINDOW_HOURS, PUBLISH_MAX_PER_SOURCE
                )
        except Exception:
            log.error("  Could not load publish queue for %s", source["name"], exc_info=True)
            queue = []

        retries = sum(1 for a in queue if a["guid"] not in new_guids)
        if retries:
            log.info("  retrying %d unposted article(s) from earlier cycles", retries)

        for article in queue:
            article["title"] = article.get("title") or ""
            article_id: int = article["_id"]
            link: str = article["link"]

            # OG extraction (best-effort, never blocks publishing)
            og_description, og_image = extract_og_tags(link)
            article_content = og_description or article.get("body") or article.get("title", "")
            image_url = og_image or article.get("image_url")

            # ── Stage: archive_files (best-effort, reports only) ──────────
            # No-op unless ARCHIVE_FILES is on and R2 creds are set.
            if is_reports_source and storage.is_enabled():
                try:
                    n_arch, n_present = _archive_report_files(article, image_url)
                    if n_arch or n_present:
                        db.log_execution(source["id"], None, "archive", "success")
                        log.info(
                            "  archived %d file(s) (%d already stored) for %s",
                            n_arch, n_present, link,
                        )
                except Exception:
                    db.log_execution(
                        source["id"], None, "archive", "failed",
                        traceback.format_exc()[:2000],
                    )
                    log.error("  archive failed for %s", link, exc_info=True)

            # ── Stage: ai_generation ──────────────────────────────────────
            summary, tags = "", ""
            try:
                summary, tags = generate_post(article["title"], article_content)
                log_article_id = None if (is_reports_source or is_hdx_source) else article_id
                db.log_execution(source["id"], log_article_id, "ai_generation", "success")

            except httpx.TimeoutException as exc:
                log_article_id = None if (is_reports_source or is_hdx_source) else article_id
                db.log_execution(
                    source["id"], log_article_id, "ai_generation", "timeout", str(exc)
                )
                log.warning("  Ollama timeout for %s", link)
                summary = _fallback_excerpt(article_content, _fallback_budget(source, article))

            except Exception:
                log_article_id = None if (is_reports_source or is_hdx_source) else article_id
                db.log_execution(
                    source["id"], log_article_id, "ai_generation", "failed",
                    traceback.format_exc()[:2000],
                )
                log.error("  AI generation failed for %s", link, exc_info=True)
                summary = _fallback_excerpt(article_content, _fallback_budget(source, article))

            # A "successful" generation can still come back empty.
            if not (summary or "").strip():
                summary = _fallback_excerpt(article_content, _fallback_budget(source, article))

            # Ensure any mentioned camps are always tagged consistently.
            tags = inject_camp_tags(article["title"] + " " + article_content, tags)

            # ── Stage: mastodon_publish ───────────────────────────────────
            try:
                post_url = publish(source, article, summary, tags, image_url)
                target_db = reports_db if is_reports_source else hdx_db if is_hdx_source else db
                recorded = _record_post(
                    target_db,
                    guid=article["guid"],
                    mastodon_url=post_url,
                    mastodon_account=source["mastodon_account"],
                    generated_summary=summary,
                    generated_tags=tags,
                )
                if not recorded:
                    # Posted but not recorded: say so explicitly rather than
                    # logging a publish failure, which would be misleading.
                    db.log_execution(
                        source["id"], None, "mastodon_publish", "unrecorded",
                        f"posted {post_url} but could not mark {article['guid']} as posted",
                    )
                    log.error("  Posted %s but could not record it; it may be re-posted", post_url)
                    continue
                log_article_id = None if (is_reports_source or is_hdx_source) else article_id
                db.log_execution(
                    source["id"], log_article_id, "mastodon_publish", "success"
                )
                log.info("  Posted: %s", post_url)

            except Exception:
                log_article_id = None if (is_reports_source or is_hdx_source) else article_id
                db.log_execution(
                    source["id"], log_article_id, "mastodon_publish", "failed",
                    traceback.format_exc()[:2000],
                )
                log.error("  Mastodon publish failed for %s", link, exc_info=True)


if __name__ == "__main__":
    run()
