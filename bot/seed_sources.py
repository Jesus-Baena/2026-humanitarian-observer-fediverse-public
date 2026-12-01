#!/usr/bin/env python3
"""
Seed the sources table with all configured feed/API sources.
Idempotent upsert keyed on name: new sources are inserted and the url, type,
account and emoji of existing ones are brought in line with this file. The
`active` flag and fetch timestamps are never touched, so a source disabled in
the database stays disabled.

Run once after applying migration 002:
  python seed_sources.py
"""
import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()

SOURCES = [
    {
        "name": "PassBlue",
        "url": "https://www.passblue.com/feed/",
        "type": "rss",
        "mastodon_account": "@news@humanitarian.observer",
        "emoji": "🔵",
    },
    {
        "name": "The Guardian",
        "url": "https://www.theguardian.com/global-development/rss",
        "type": "rss",
        "mastodon_account": "@news@humanitarian.observer",
        "emoji": "🌍",
    },
    {
        "name": "ICRC",
        "url": "https://www.icrc.org/en/rss/news",
        "type": "rss",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "MSF",
        "url": None,   # "api" sources: url = ReliefWeb source shortname (NULL = MSF)
        "type": "api",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "OCHA",
        "url": "https://www.unocha.org/rss.xml",
        "type": "rss",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "Oxfam",
        "url": "https://www.oxfam.org/rss.xml",
        "type": "rss",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "Save the Children",
        "url": "Save the Children",   # ReliefWeb API (the org's own RSS feed is gone)
        "type": "api",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "The New Humanitarian",
        "url": "https://www.thenewhumanitarian.org/rss/all.xml",
        "type": "rss",
        "mastodon_account": "@news@humanitarian.observer",
        "emoji": "📰",
    },
    {
        "name": "UN News",
        "url": "https://news.un.org/feed/subscribe/en/news/topic/humanitarian-aid/feed/rss.xml",
        "type": "rss",
        "mastodon_account": "@news@humanitarian.observer",
        "emoji": "🇺🇳",
    },
    {
        "name": "UNHCR",
        "url": "UNHCR",   # ReliefWeb API (the org's own RSS feed is gone)
        "type": "api",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "UNICEF",
        "url": "UNICEF",   # ReliefWeb API (the org's own RSS feed is gone)
        "type": "api",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "WFP",
        "url": "WFP",   # ReliefWeb API (the org's own RSS feed is gone)
        "type": "api",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "WHO",
        "url": "https://news.un.org/feed/subscribe/en/news/topic/health/feed/rss.xml",
        "type": "rss",
        "mastodon_account": "@press@humanitarian.observer",
        "emoji": "📢",
    },
    {
        "name": "ReliefWeb Reports",
        "url": None,
        "type": "reliefweb-reports",
        "mastodon_account": "@reports@humanitarian.observer",
        "emoji": "📋",
    },
    {
        "name": "HDX Data",
        "url": "https://data.humdata.org/api/3/action/package_search",
        "type": "hdx",
        "mastodon_account": "@data@humanitarian.observer",
        "emoji": "📊",
    },
]


def main() -> None:
    conn = psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 5432)),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )
    try:
        changed = 0
        with conn.cursor() as cur:
            for source in SOURCES:
                cur.execute(
                    """
                    INSERT INTO sources (name, url, type, mastodon_account, emoji)
                    VALUES (%(name)s, %(url)s, %(type)s, %(mastodon_account)s, %(emoji)s)
                    ON CONFLICT (name) DO UPDATE
                    SET url              = EXCLUDED.url,
                        type             = EXCLUDED.type,
                        mastodon_account = EXCLUDED.mastodon_account,
                        emoji            = EXCLUDED.emoji
                    WHERE (sources.url, sources.type, sources.mastodon_account, sources.emoji)
                          IS DISTINCT FROM
                          (EXCLUDED.url, EXCLUDED.type, EXCLUDED.mastodon_account, EXCLUDED.emoji)
                    """,
                    source,
                )
                changed += cur.rowcount
        conn.commit()
        print(f"Done — {len(SOURCES)} sources in sync ({changed} inserted or updated).")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
