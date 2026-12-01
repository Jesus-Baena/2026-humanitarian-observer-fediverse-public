import os
import json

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
    Insert report article into dedicated Reports DB.
    Returns (is_new, article_id). is_new=False when guid already exists.
    """
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH ins AS (
                    INSERT INTO reports (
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


def file_already_archived(guid: str, original_url: str) -> bool:
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM report_files WHERE guid = %s AND original_url = %s",
                (guid, original_url),
            )
            return cur.fetchone() is not None
    finally:
        conn.close()


def save_report_file(
    report_id: int | None,
    guid: str,
    kind: str,
    original_url: str,
    object_key: str,
    filename: str | None,
    mimetype: str | None,
    size_bytes: int | None,
    sha256: str | None,
) -> None:
    """Record one archived file. Idempotent on (guid, original_url)."""
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO report_files (
                    report_id, guid, kind, original_url, object_key,
                    filename, mimetype, size_bytes, sha256
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (guid, original_url) DO NOTHING
                """,
                (
                    report_id, guid, kind, original_url, object_key,
                    filename, mimetype, size_bytes, sha256,
                ),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_unposted(window_hours: int, limit: int) -> list[dict]:
    """
    Report rows saved within the last `window_hours` but never posted,
    oldest first: this cycle's new items plus earlier failed publishes.
    """
    conn = _connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id AS "_id", guid, title, link, source_name, source_feed,
                       body, image_url, published_at, mastodon_account, api_payload
                FROM reports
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
                UPDATE reports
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
