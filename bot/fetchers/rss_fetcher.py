import calendar
import logging
import os
import re
import time
from datetime import datetime, timezone

import feedparser
import httpx

from .base_fetcher import BaseFetcher

log = logging.getLogger(__name__)

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")

_HTML_ENTITIES = {
    "&nbsp;": " ", "&amp;": "&", "&lt;": "<",
    "&gt;": ">", "&quot;": '"', "&#39;": "'",
}

# Skip entries older than this, so a new or re-pointed feed does not post its
# whole back catalogue (and feeds that resurface old items stay quiet).
MAX_ENTRY_AGE_DAYS = int(os.environ.get("RSS_MAX_ENTRY_AGE_DAYS", "7"))

_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; HumanitarianObserverBot/1.0; +https://humanitarian.observer)",
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
}


def _strip_html(text: str) -> str:
    text = _HTML_TAG_RE.sub(" ", text)
    for entity, replacement in _HTML_ENTITIES.items():
        text = text.replace(entity, replacement)
    return _SPACE_RE.sub(" ", text).strip()


class RssFetcher(BaseFetcher):
    def fetch(self, source: dict) -> list[dict]:
        # Pre-fetch with httpx so redirects and encoding are handled correctly,
        # then pass raw bytes to feedparser (avoids feedparser's urllib quirks
        # with BOM, charset mismatches, and some bozo feeds).
        # HTTP, network and parse errors propagate so the pipeline records a
        # failed fetch; a dead feed must not look like "0 new articles".
        try:
            resp = httpx.get(
                source["url"], headers=_HEADERS, follow_redirects=True, timeout=30
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"HTTP {exc.response.status_code} fetching {source['name']} ({source['url']})"
            ) from exc
        raw = resp.content  # bytes; feedparser detects charset from the XML declaration

        feed = feedparser.parse(raw)
        if feed.bozo and not feed.entries:
            raise ValueError(
                f"Malformed feed for {source['name']} ({source['url']}): {feed.bozo_exception}"
            )

        cutoff = time.time() - MAX_ENTRY_AGE_DAYS * 86400
        articles = []
        for entry in feed.entries:
            parsed = entry.get("published_parsed") or entry.get("updated_parsed")
            if parsed and calendar.timegm(parsed) < cutoff:
                continue

            guid = (entry.get("id") or entry.get("link") or "").strip()
            if not guid:
                continue

            link = entry.get("link", "").strip() or guid
            title = entry.get("title", "").strip()

            # Body: prefer full content block, fall back to summary / description
            body = ""
            if entry.get("content"):
                body = entry["content"][0].get("value", "")
            elif entry.get("summary"):
                body = entry["summary"]
            elif entry.get("description"):
                body = entry["description"]
            body = _strip_html(body)

            # Image from enclosure (RSS <enclosure type="image/...">)
            image_url = None
            for enc in entry.get("enclosures", []):
                if enc.get("type", "").startswith("image/"):
                    image_url = enc.get("url") or None
                    break

            # Normalise to ISO-8601 UTC from the parsed struct; the raw header
            # string is free-form and can be something Postgres cannot cast.
            published_at = (
                datetime.fromtimestamp(calendar.timegm(parsed), tz=timezone.utc).isoformat()
                if parsed else None
            )

            articles.append(
                {
                    "guid": guid,
                    "title": title,
                    "link": link,
                    "source_name": source["name"],
                    "source_feed": source["url"],
                    "body": body,
                    "image_url": image_url,
                    "published_at": published_at,
                    "mastodon_account": source["mastodon_account"],
                }
            )

        log.info("RssFetcher: %d entries from %s", len(articles), source["name"])
        return articles
