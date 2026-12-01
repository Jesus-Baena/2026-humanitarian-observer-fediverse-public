import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
import pytest

from fetchers.rss_fetcher import RssFetcher
from publisher import MASTODON_LIMIT, _counted_length, _fit_status_text

LINK = "https://reliefweb.int/report/syrian-arab-republic/" + "a-very-long-slug-" * 10
SUMMARY = (
    "Fighting displaced thousands of families across the region this week. "
    "Aid agencies warn that water and health services are close to collapse. "
    "Access remains restricted in several districts."
)
TAGS = "#Syria #Displacement #WASH #Health #ProtectionOfCivilians #AnticipatoryAction"


def test_short_post_is_untouched():
    text, summary = _fit_status_text("📋", "Short title", SUMMARY, LINK, "#Syria")
    assert summary == SUMMARY
    assert text.endswith("#Syria")
    assert _counted_length(text) <= MASTODON_LIMIT


def test_url_counts_as_23_chars():
    assert _counted_length("see " + LINK) == len("see ") + 23


@pytest.mark.parametrize("title_len", [150, 250, 330, 400, 480, 600])
def test_long_titles_always_fit(title_len):
    title = ("Brief: recent developments in south-west Syria " * 20)[:title_len]
    text, _ = _fit_status_text("📋", title, SUMMARY, LINK, TAGS)
    assert _counted_length(text) <= MASTODON_LIMIT
    assert LINK in text  # the link is never dropped


def test_sheds_summary_before_tags():
    title = "X" * 250
    text, summary = _fit_status_text("📋", title, SUMMARY, LINK, TAGS)
    assert _counted_length(text) <= MASTODON_LIMIT
    assert summary != SUMMARY
    assert "#Syria" in text


def test_rss_http_error_raises(monkeypatch):
    def fake_get(url, **kwargs):
        return httpx.Response(404, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", fake_get)
    with pytest.raises(RuntimeError, match="HTTP 404"):
        RssFetcher().fetch({"name": "UNICEF", "url": "https://example.org/rss",
                            "mastodon_account": "@press@x"})
