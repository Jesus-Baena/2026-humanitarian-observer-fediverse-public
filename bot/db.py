import os
import logging
import traceback

import psycopg2
import psycopg2.extras

log = logging.getLogger(__name__)


def _connect():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 5432)),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def get_sources_to_fetch(limit: int = 4) -> list[dict]:
    """Return up to `limit` active sources ordered by oldest last_fetched_at first."""
    conn = _connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id, name, url, type, mastodon_account, emoji
                FROM sources
                WHERE active = true
                ORDER BY last_fetched_at ASC NULLS FIRST
                LIMIT %s
                """,
                (limit,),
            )
            return [dict(row) for row in cur.fetchall()]
    finally:
        conn.close()


def save_article(article: dict) -> tuple[bool, int | None]:
    """
    Insert article into articles. Returns (is_new, article_id).
    is_new=False when the guid already exists (duplicate).
    """
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH ins AS (
                    INSERT INTO articles (
                        guid, title, link, source_name, source_feed,
                        body, image_url, published_at, fetched_at, mastodon_account
                    )
                    VALUES (
                        %(guid)s, %(title)s, %(link)s, %(source_name)s, %(source_feed)s,
                        %(body)s, %(image_url)s, %(published_at)s::timestamptz, NOW(), %(mastodon_account)s
                    )
                    ON CONFLICT (guid) DO NOTHING
                    RETURNING id
                )
                SELECT id FROM ins
                """,
                article,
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


def get_unposted(source_name: str, window_hours: int, limit: int) -> list[dict]:
    """
    Articles of `source_name` saved within the last `window_hours` but never
    posted, oldest first. These are this cycle's new articles plus earlier
    ones whose publish failed (e.g. Mastodon was down).
    """
    conn = _connect()
    try:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(
                """
                SELECT id AS "_id", guid, title, link, source_name, source_feed,
                       body, image_url, published_at, mastodon_account
                FROM articles
                WHERE source_name = %s
                  AND posted_at IS NULL
                  AND fetched_at > NOW() - make_interval(hours => %s)
                ORDER BY fetched_at, id
                LIMIT %s
                """,
                (source_name, window_hours, limit),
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
                UPDATE articles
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


def update_last_fetched(source_id: int) -> None:
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE sources SET last_fetched_at = NOW() WHERE id = %s",
                (source_id,),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def log_execution(
    source_id: int | None,
    article_id: int | None,
    stage: str,
    status: str,
    error_message: str = None,
) -> None:
    """Write a pipeline stage outcome to executions. Never raises — logging must not crash the bot."""
    try:
        conn = _connect()
    except Exception:
        log.warning("Failed to write execution log (no DB connection): %s", traceback.format_exc())
        return
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO executions (source_id, article_id, stage, status, error_message, created_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                """,
                (source_id, article_id, stage, status, error_message),
            )
        conn.commit()
    except Exception:
        log.warning("Failed to write execution log: %s", traceback.format_exc())
        try:
            conn.rollback()
        except Exception:
            pass
    finally:
        conn.close()
