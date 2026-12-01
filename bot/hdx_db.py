import json
import os

import psycopg2
import psycopg2.extras


def _connect():
    schema = os.environ.get("REPORTS_DB_SCHEMA", "humanitarian_reports")
    return psycopg2.connect(
        host=os.environ["REPORTS_DB_HOST"],
        port=int(os.environ.get("REPORTS_DB_PORT", 5432)),
        dbname=os.environ["REPORTS_DB_NAME"],
        user=os.environ["REPORTS_DB_USER"],
        password=os.environ["REPORTS_DB_PASSWORD"],
        options=f"-c search_path={schema},public",
    )


def save_article(article: dict) -> tuple[bool, int | None]:
    """
    Insert HDX dataset article into dedicated Reports DB.
    Returns (is_new, article_id). is_new=False when guid already exists.
    """
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH ins AS (
                    INSERT INTO hdx_reports (
                        guid, title, link, source_name, source_feed,
                        body, image_url, published_at, fetched_at, mastodon_account,
                        api_payload
                    )
                    VALUES (
                        %(guid)s, %(title)s, %(link)s, %(source_name)s, %(source_feed)s,
                        %(body)s, %(image_url)s, %(published_at)s::timestamptz, NOW(), %(mastodon_account)s,
                        %(api_payload)s::jsonb
                    )
                    ON CONFLICT (guid) DO NOTHING
                    RETURNING id
                )
                SELECT id FROM ins
                """,
                {
                    **article,
                    "api_payload": json.dumps(article.get("api_payload") or {}),
                },
            )
            row = cur.fetchone()
        conn.commit()
        if row:
            return True, row[0]
        return False, None
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_unposted(window_hours: int, limit: int) -> list[dict]:
    """
    HDX dataset rows saved within the last `window_hours` but never posted,
    oldest first: this cycle's new items plus earlier failed publishes.
    """
    conn = _connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id AS "_id", guid, title, link, source_name, source_feed,
                       body, image_url, published_at, mastodon_account, api_payload
                FROM hdx_reports
                WHERE posted_at IS NULL
                  AND fetched_at > NOW() - make_interval(hours => %s)
                ORDER BY fetched_at, id
                LIMIT %s
                """,
                (window_hours, limit),
            )
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def update_mastodon_status(
    guid: str,
    mastodon_url: str,
    mastodon_account: str,
    generated_summary: str = None,
    generated_tags: str = None,
) -> None:
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE hdx_reports
                SET mastodon_url      = %s,
                    mastodon_account  = %s,
                    posted_at         = NOW(),
                    generated_summary = %s,
                    generated_tags    = %s
                WHERE guid = %s
                """,
                (mastodon_url, mastodon_account, generated_summary, generated_tags, guid),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()