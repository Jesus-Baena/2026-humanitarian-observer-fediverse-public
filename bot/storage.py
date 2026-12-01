"""
Object-storage archival for report files (PDFs / maps / images) into an
S3-compatible bucket (Cloudflare R2).

Gated by ARCHIVE_FILES — when off (default) or when credentials are missing,
is_enabled() returns False and the pipeline skips archiving entirely, so this
module is a no-op until R2 is wired up.

Env:
    ARCHIVE_FILES          on|off   (default off)
    S3_ENDPOINT            https://<acct>.r2.cloudflarestorage.com
    S3_BUCKET              bucket name
    S3_ACCESS_KEY_ID       R2 access key id
    S3_SECRET_ACCESS_KEY   R2 secret access key
    S3_REGION              default "auto"
    ARCHIVE_MAX_BYTES      per-file size cap (default 104857600 = 100 MiB)
"""
import hashlib
import logging
import os
import re

import httpx

log = logging.getLogger(__name__)

ARCHIVE_FILES = os.environ.get("ARCHIVE_FILES", "off").strip().lower() in ("1", "true", "on", "yes")
S3_ENDPOINT = os.environ.get("S3_ENDPOINT", "").strip()
S3_BUCKET = os.environ.get("S3_BUCKET", "").strip()
S3_ACCESS_KEY_ID = os.environ.get("S3_ACCESS_KEY_ID", "").strip()
S3_SECRET_ACCESS_KEY = os.environ.get("S3_SECRET_ACCESS_KEY", "").strip()
S3_REGION = os.environ.get("S3_REGION", "auto").strip()
ARCHIVE_MAX_BYTES = int(os.environ.get("ARCHIVE_MAX_BYTES", 100 * 1024 * 1024))
DOWNLOAD_TIMEOUT = int(os.environ.get("ARCHIVE_DOWNLOAD_TIMEOUT", 60))

_client = None
_unsafe = re.compile(r"[^A-Za-z0-9._-]+")


def is_enabled() -> bool:
    return bool(
        ARCHIVE_FILES
        and S3_ENDPOINT
        and S3_BUCKET
        and S3_ACCESS_KEY_ID
        and S3_SECRET_ACCESS_KEY
    )


def _s3():
    global _client
    if _client is None:
        import boto3
        from botocore.config import Config

        _client = boto3.client(
            "s3",
            endpoint_url=S3_ENDPOINT,
            aws_access_key_id=S3_ACCESS_KEY_ID,
            aws_secret_access_key=S3_SECRET_ACCESS_KEY,
            region_name=S3_REGION,
            config=Config(
                signature_version="s3v4",
                retries={"max_attempts": 3, "mode": "standard"},
            ),
        )
    return _client


def _safe(name: str) -> str:
    name = (name or "").strip().split("?")[0].rsplit("/", 1)[-1]
    name = _unsafe.sub("_", name).strip("._")
    return name or "file"


def object_key(prefix: str, guid: str, filename: str) -> str:
    """e.g. reports/4218369/Somalia-Health-Snapshot.pdf"""
    return f"{prefix}/{_safe(guid)}/{_safe(filename)}"


def archive_url(url: str, key: str, mimetype_hint: str | None = None) -> dict | None:
    """
    Download `url` and upload it to the bucket at `key`. Returns metadata
    (object_key, size, sha256, mimetype) on success, or None on failure.
    Best-effort: never raises; callers treat None as "skip".
    """
    if not is_enabled():
        return None
    try:
        with httpx.Client(timeout=DOWNLOAD_TIMEOUT, follow_redirects=True) as http:
            resp = http.get(url)
            resp.raise_for_status()
            data = resp.content
        if not data:
            log.warning("archive: empty body for %s", url)
            return None
        if len(data) > ARCHIVE_MAX_BYTES:
            log.warning("archive: %s exceeds cap (%d > %d), skipping", url, len(data), ARCHIVE_MAX_BYTES)
            return None

        content_type = (
            mimetype_hint
            or (resp.headers.get("content-type") or "").split(";")[0].strip()
            or "application/octet-stream"
        )
        sha256 = hashlib.sha256(data).hexdigest()

        _s3().put_object(
            Bucket=S3_BUCKET,
            Key=key,
            Body=data,
            ContentType=content_type,
            Metadata={"source-url": url[:1024], "sha256": sha256},
        )
        log.info("archived %s -> s3://%s/%s (%d bytes)", url, S3_BUCKET, key, len(data))
        return {
            "object_key": key,
            "size": len(data),
            "sha256": sha256,
            "mimetype": content_type,
        }
    except Exception:
        log.exception("archive failed for %s", url)
        return None
