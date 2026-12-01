import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
import pytest

import main
import publisher
from fetchers.rss_fetcher import RssFetcher


# ── token routing ────────────────────────────────────────────────────────────

@pytest.fixture
def tokens(monkeypatch):
    for name in ("NEWS", "PRESS", "REPORTS", "DATA"):
        monkeypatch.setenv(f"MASTODON_{name}_TOKEN", f"tok-{name.lower()}")
        monkeypatch.delenv(f"HUMANOBS_BOT_{name}_TOKEN", raising=False)


@pytest.mark.parametrize("account,expected", [
    ("@news@humanitarian.observer", "tok-news"),
    ("@press@humanitarian.observer", "tok-press"),
    ("@Reports@humanitarian.observer", "tok-reports"),
    ("data", "tok-data"),
    # The domain must not influence routing.
    ("@press@news.example.org", "tok-press"),
    ("@data@reports.example.org", "tok-data"),
])
def test_token_matches_local_username_only(tokens, account, expected):
    assert publisher._token_for(account) == expected


@pytest.mark.parametrize("account", ["@alerts@humanitarian.observer", "@newsroom@x.org", ""])
def test_unknown_account_fails_closed(tokens, account):
    with pytest.raises(KeyError):
        publisher._token_for(account)


def test_missing_token_raises(tokens, monkeypatch):
    monkeypatch.setenv("MASTODON_NEWS_TOKEN", "  ")
    with pytest.raises(KeyError):
        publisher._token_for("@news@humanitarian.observer")


def test_legacy_env_name_still_works(tokens, monkeypatch):
    monkeypatch.delenv("MASTODON_DATA_TOKEN")
    monkeypatch.setenv("HUMANOBS_BOT_DATA_TOKEN", "legacy ")
    assert publisher._token_for("@data@humanitarian.observer") == "legacy"


# ── idempotent publishing ────────────────────────────────────────────────────

class _FakeClient:
    def __init__(self):
        self.calls = []

    def status_post(self, **kwargs):
        self.calls.append(kwargs)
        return {"url": "https://example.org/@news/1"}


def _publish(monkeypatch, guid):
    client = _FakeClient()
    monkeypatch.setattr(publisher, "_get_client", lambda account: client)
    source = {"mastodon_account": "@news@humanitarian.observer", "emoji": "📰", "name": "X"}
    article = {"guid": guid, "title": "Title", "link": "https://example.org/a"}
    publisher.publish(source, article, "Summary.", "#Tag", None)
    return client.calls[0]["idempotency_key"]


def test_same_article_gets_same_idempotency_key(monkeypatch):
    assert _publish(monkeypatch, "guid-1") == _publish(monkeypatch, "guid-1")


def test_different_articles_get_different_keys(monkeypatch):
    assert _publish(monkeypatch, "guid-1") != _publish(monkeypatch, "guid-2")


# ── recording a publish ──────────────────────────────────────────────────────

class _FlakyDb:
    def __init__(self, failures):
        self.failures = failures
        self.calls = 0

    def update_mastodon_status(self, **fields):
        self.calls += 1
        if self.calls <= self.failures:
            raise RuntimeError("db down")


def test_record_post_retries_then_succeeds(monkeypatch):
    monkeypatch.setattr(main.time, "sleep", lambda s: None)
    flaky = _FlakyDb(failures=2)
    assert main._record_post(flaky, guid="g") is True
    assert flaky.calls == 3


def test_record_post_gives_up_without_raising(monkeypatch):
    monkeypatch.setattr(main.time, "sleep", lambda s: None)
    flaky = _FlakyDb(failures=99)
    assert main._record_post(flaky, guid="g") is False
    assert flaky.calls == 3


def test_clean_strips_nul_bytes_and_keeps_other_types():
    cleaned = main._clean({"title": "a\x00b", "body": None, "api_payload": {"k": 1}})
    assert cleaned == {"title": "ab", "body": None, "api_payload": {"k": 1}}


# ── RSS timestamps ───────────────────────────────────────────────────────────

FEED = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><guid>dated</guid><link>https://example.org/1</link><title>Dated</title>
<pubDate>%s</pubDate></item>
<item><guid>garbled</guid><link>https://example.org/2</link><title>Garbled</title>
<pubDate>next Tuesday-ish</pubDate></item>
</channel></rss>"""


def test_published_at_is_iso_or_none(monkeypatch):
    from email.utils import formatdate
    body = FEED % formatdate(usegmt=True).encode()
    monkeypatch.setattr(
        httpx, "get",
        lambda *a, **k: httpx.Response(200, content=body, request=httpx.Request("GET", "https://example.org/feed")),
    )
    source = {"name": "X", "url": "https://example.org/feed", "mastodon_account": "@news@humanitarian.observer"}
    articles = {a["guid"]: a for a in RssFetcher().fetch(source)}

    assert articles["dated"]["published_at"].endswith("+00:00")
    # An unparseable date must not reach Postgres as free text.
    assert articles["garbled"]["published_at"] is None
