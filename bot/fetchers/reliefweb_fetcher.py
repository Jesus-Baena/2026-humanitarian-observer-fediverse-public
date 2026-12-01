import re
import logging
import os
from datetime import datetime, timedelta, timezone

import httpx

from .base_fetcher import BaseFetcher

log = logging.getLogger(__name__)

RELIEFWEB_API_URL = (
    "https://api.reliefweb.int/v2/reports"
)

RELIEFWEB_APPNAME = os.environ.get("RELIEFWEB_APPNAME", "humanitarian.observer")

# Press releases are fetched per organisation: an "api" source's `url` column
# holds its ReliefWeb source shortname (NULL means MSF, the original source).
DEFAULT_PRESS_SHORTNAME = "MSF"

# Only look at items ReliefWeb added recently, so switching a source over to
# the API does not flood the account with the organisation's back catalogue.
PRESS_MAX_AGE_DAYS = int(os.environ.get("RELIEFWEB_PRESS_MAX_AGE_DAYS", "3"))


def _press_release_query(shortname: str) -> dict:
    since = datetime.now(timezone.utc) - timedelta(days=PRESS_MAX_AGE_DAYS)
    return {
        "filter": {
            "operator": "AND",
            "conditions": [
                {"field": "source.shortname", "value": shortname},
                {"field": "format.name", "value": "News and Press Release"},
                {"field": "language.code", "value": "en"},
                {"field": "date.created", "value": {"from": since.replace(microsecond=0).isoformat()}},
            ],
        },
        "fields": {"include": ["title", "url_alias", "date", "body", "image"]},
        "limit": 20,
        "sort": ["date.created:desc"],
    }


_HTML_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")


def _strip(text: str) -> str:
    text = _HTML_RE.sub(" ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)   # markdown links → label
    text = re.sub(r"#{1,6}\s*", "", text)                   # markdown headings
    text = re.sub(r"[*_]{1,2}([^*_]+)[*_]{1,2}", r"\1", text)  # bold / italic
    return _SPACE_RE.sub(" ", text).strip()


class ReliefWebFetcher(BaseFetcher):
    def fetch(self, source: dict) -> list[dict]:
        shortname = source.get("url") or DEFAULT_PRESS_SHORTNAME
        with httpx.Client(timeout=20) as client:
            resp = client.post(
                RELIEFWEB_API_URL,
                params={"appname": RELIEFWEB_APPNAME},
                json=_press_release_query(shortname),
            )
            resp.raise_for_status()

        articles = []
        for report in resp.json().get("data", []):
            f = report.get("fields", {})
            title = (f.get("title") or "").strip()
            if not title:
                continue

            raw_alias = f.get("url_alias") or ""
            if raw_alias:
                link = (
                    raw_alias
                    if raw_alias.startswith("http")
                    else f"https://reliefweb.int{raw_alias}"
                )
            else:
                link = f"https://reliefweb.int/node/{report['id']}"

            articles.append(
                {
                    "guid": str(report["id"]),
                    "title": title,
                    "link": link,
                    "source_name": source["name"],
                    "source_feed": "reliefweb-api",
                    "body": _strip(f.get("body") or ""),
                    "image_url": (f.get("image") or {}).get("url") or None,
                    "published_at": ((f.get("date") or {}).get("original")) or None,
                    "mastodon_account": source["mastodon_account"],
                }
            )

        log.info("ReliefWebFetcher: %d %s press releases", len(articles), shortname)
        return articles


RELIEFWEB_REPORTS_QUERY = {
    # "file" pulls the attachment list (PDFs / maps) into api_payload.fields.file
    # so the bot can archive them when ARCHIVE_FILES is enabled (see storage.py).
    "fields": {"include": ["title", "url_alias", "date", "body", "image", "source", "file"]},
    "limit": 20,
    "sort": ["date:desc"],
}


class ReliefWebReportsFetcher(BaseFetcher):
    def fetch(self, source: dict) -> list[dict]:
        with httpx.Client(timeout=20) as client:
            resp = client.post(
                RELIEFWEB_API_URL,
                params={"appname": RELIEFWEB_APPNAME},
                json=RELIEFWEB_REPORTS_QUERY,
            )
            resp.raise_for_status()

        articles = []
        for report in resp.json().get("data", []):
            f = report.get("fields", {})
            report_id = report.get("id")
            title = (f.get("title") or "").strip() or f"ReliefWeb report {report_id}"

            raw_alias = f.get("url_alias") or ""
            if raw_alias:
                link = (
                    raw_alias
                    if raw_alias.startswith("http")
                    else f"https://reliefweb.int{raw_alias}"
                )
            else:
                link = f"https://reliefweb.int/node/{report['id']}"

            source_list = f.get("source") or []
            source_name = (source_list[0].get("name") if source_list else None) or source["name"]

            articles.append(
                {
                    "guid": str(report_id),
                    "title": title,
                    "link": link,
                    "source_name": source_name,
                    "source_feed": "reliefweb-api",
                    "body": _strip(f.get("body") or ""),
                    "image_url": (f.get("image") or {}).get("url") or None,
                    "published_at": ((f.get("date") or {}).get("original")) or None,
                    "mastodon_account": source["mastodon_account"],
                    "api_payload": report,
                }
            )

        log.info("ReliefWebReportsFetcher: %d reports", len(articles))
        return articles
