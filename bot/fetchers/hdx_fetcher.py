import logging
import os
import re

import httpx

from .base_fetcher import BaseFetcher

log = logging.getLogger(__name__)

HDX_API_URL = os.environ.get(
    "HDX_API_URL", "https://data.humdata.org/api/3/action/package_search"
)
HDX_SITE_URL = os.environ.get("HDX_SITE_URL", "https://data.humdata.org")
HDX_RESULTS_LIMIT = int(os.environ.get("HDX_RESULTS_LIMIT", "20"))
HDX_RECENT_DAYS = int(os.environ.get("HDX_RECENT_DAYS", "7"))

_HTML_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")


def _strip(text: str) -> str:
    text = _HTML_RE.sub(" ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return _SPACE_RE.sub(" ", text).strip()


def _dataset_link(dataset: dict) -> str:
    name = (dataset.get("name") or "").strip()
    if name:
        return f"{HDX_SITE_URL.rstrip('/')}/dataset/{name}"
    return f"{HDX_SITE_URL.rstrip('/')}/dataset/{dataset.get('id', '')}"


class HdxFetcher(BaseFetcher):
    def fetch(self, source: dict) -> list[dict]:
        headers = {"User-Agent": "HumanitarianObserverBot/1.0 (+https://humanitarian.observer)"}
        api_key = (os.environ.get("HDX_API_KEY") or "").strip()
        if api_key:
            headers["Authorization"] = api_key

        rows = max(1, min(HDX_RESULTS_LIMIT, 100))
        recent_days = max(1, HDX_RECENT_DAYS)
        fq = (
            f"metadata_created:[NOW-{recent_days}DAYS TO NOW] "
            f"OR metadata_modified:[NOW-{recent_days}DAYS TO NOW]"
        )
        params = {
            "rows": rows,
            "start": 0,
            "sort": "metadata_modified desc",
            "fq": fq,
        }

        with httpx.Client(timeout=25, follow_redirects=True, headers=headers) as client:
            resp = client.get(HDX_API_URL, params=params)
            resp.raise_for_status()
            payload = resp.json()

        if not payload.get("success"):
            raise ValueError("HDX package_search returned success=false")

        results = (payload.get("result") or {}).get("results") or []
        articles: list[dict] = []

        for dataset in results:
            dataset_id = str(dataset.get("id") or "").strip()
            if not dataset_id:
                continue

            title = (dataset.get("title") or "").strip()
            if not title:
                title = (dataset.get("name") or "").strip() or f"HDX dataset {dataset_id}"

            notes = _strip(dataset.get("notes") or "")
            org = dataset.get("organization") or {}
            organization_title = (org.get("title") or "").strip()

            articles.append(
                {
                    "guid": dataset_id,
                    "title": title,
                    "link": _dataset_link(dataset),
                    "source_name": organization_title or source["name"],
                    "source_feed": "hdx-api",
                    "body": notes,
                    "image_url": None,
                    "published_at": dataset.get("metadata_modified")
                    or dataset.get("metadata_created"),
                    "mastodon_account": source["mastodon_account"],
                    "api_payload": dataset,
                }
            )

        log.info("HdxFetcher: %d datasets", len(articles))
        return articles