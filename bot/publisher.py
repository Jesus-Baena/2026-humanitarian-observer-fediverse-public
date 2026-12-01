import hashlib
import io
import logging
import os
import re

import httpx
from mastodon import Mastodon

log = logging.getLogger(__name__)

_clients: dict[str, Mastodon] = {}
_media_disabled_accounts: set[str] = set()

# Feature flags from environment
SUMMARY_BUDGET_MODE = os.environ.get("SUMMARY_BUDGET_MODE", "dynamic")  # dynamic or fixed
LINK_LABEL_MODE = os.environ.get("LINK_LABEL_MODE", "dedicate")  # dedicate or off
MEDIA_METADATA_MODE = os.environ.get("MEDIA_METADATA_MODE", "on")  # on or off

MASTODON_LIMIT = 500
LINK_COUNTED_AS = 23  # Mastodon counts every URL as 23 chars
_URL_RE = re.compile(r"https?://\S+")


# Bot account (local username) → env var holding its access token.
_TOKEN_ENV = {
    "news": "MASTODON_NEWS_TOKEN",
    "press": "MASTODON_PRESS_TOKEN",
    "reports": "MASTODON_REPORTS_TOKEN",
    "data": "MASTODON_DATA_TOKEN",
}


def _token_for(mastodon_account: str) -> str:
    """
    Resolve the access token for "@name@domain" (or "name"). Matches the local
    username exactly and fails closed: an unknown account never falls back to
    another account's token.
    """
    username = mastodon_account.strip().lstrip("@").split("@", 1)[0].lower()
    env_name = _TOKEN_ENV.get(username)
    if env_name is None:
        raise KeyError(
            f"No token mapping for Mastodon account {mastodon_account!r} "
            f"(known: {', '.join(sorted(_TOKEN_ENV))})"
        )
    # HUMANOBS_BOT_<NAME>_TOKEN is the legacy name, still honoured.
    token = os.environ.get(env_name) or os.environ.get(f"HUMANOBS_BOT_{username.upper()}_TOKEN")
    if not token or not token.strip():
        raise KeyError(f"Missing Mastodon token: set {env_name} for {mastodon_account}")
    return token.strip()


def _idempotency_key(account: str, guid: str) -> str:
    """Stable per (account, article) so a retried publish cannot double-post."""
    return hashlib.sha256(f"{account}\n{guid}".encode()).hexdigest()


def _get_client(mastodon_account: str) -> Mastodon:
    if mastodon_account not in _clients:
        base_url = os.environ.get("MASTODON_BASE_URL", "https://humanitarian.observer")
        token = _token_for(mastodon_account)
        _clients[mastodon_account] = Mastodon(
            access_token=token,
            api_base_url=base_url,
        )
    return _clients[mastodon_account]


def calculate_summary_budget(emoji: str, title: str, tags: str) -> int:
    """
    Calculate available characters for summary given title and tags.
    Mastodon limit: 500 chars. Links are counted as 23 chars regardless of actual length.

    Budget = 500 - (title_block + link_block + topics_block + newlines + safety_margin)
    Returns: Max chars available for summary, guaranteed to keep post under 500 chars.
    """
    if SUMMARY_BUDGET_MODE == "fixed":
        return 260

    SAFETY_MARGIN = 20

    title_block = f"{emoji} {title}"
    link_label = "🔗 Read more: " if LINK_LABEL_MODE == "dedicate" else ""
    topics_block = tags if tags else ""

    used = len(title_block) + len(link_label) + LINK_COUNTED_AS + len(topics_block)
    used += len("\n\n") * (2 + (1 if topics_block else 0))
    used += SAFETY_MARGIN

    available = max(150, MASTODON_LIMIT - used)  # Minimum 150 chars for summary
    return min(available, 380)  # Cap at 380 to be conservative


def trim_summary(summary: str, summary_budget: int) -> str:
    """Trim summary to fit budget, preferring complete sentences over fragments."""
    clean_summary = summary.strip()
    if len(clean_summary) <= summary_budget:
        return clean_summary

    clipped = clean_summary[:summary_budget].rstrip()
    sentence_ends = list(re.finditer(r"[.!?](?:[\"')\]]+)?(?:\s|$)", clipped))
    if sentence_ends:
        return clipped[: sentence_ends[-1].end()].rstrip()

    return clipped


def _assemble_status_text(
    emoji: str,
    title: str,
    summary: str,
    link: str,
    tags: str,
) -> str:
    """
    Assemble the final status text with respect to character budget and feature flags.
    """
    parts = [f"{emoji} {title}"]

    if summary:
        parts.append(summary)

    if LINK_LABEL_MODE == "dedicate":
        parts.append(f"🔗 Read more: {link}")
    else:
        parts.append(link)

    if tags:
        parts.append(tags)

    return "\n\n".join(parts)


def _counted_length(text: str) -> int:
    """Length as Mastodon's validator sees it (URLs count as LINK_COUNTED_AS)."""
    return len(_URL_RE.sub("x" * LINK_COUNTED_AS, text))


def _fit_status_text(
    emoji: str,
    title: str,
    summary: str,
    link: str,
    tags: str,
) -> tuple[str, str]:
    """
    Assemble the status and guarantee it fits MASTODON_LIMIT.

    The summary budget has a 150-char floor, so a long title plus tags can
    overflow; Mastodon then rejects the post with 422. Shed characters from
    the summary first, then trailing tags, then the title.
    Returns (status_text, final_summary).
    """
    summary = trim_summary(summary, calculate_summary_budget(emoji, title, tags))
    tag_list = tags.split() if tags else []

    def build() -> str:
        return _assemble_status_text(emoji, title, summary, link, " ".join(tag_list))

    text = build()
    overflow = _counted_length(text) - MASTODON_LIMIT
    if overflow > 0 and summary:
        summary = trim_summary(summary, max(0, len(summary) - overflow))
        text = build()
        overflow = _counted_length(text) - MASTODON_LIMIT
    while overflow > 0 and tag_list:
        tag_list.pop()
        text = build()
        overflow = _counted_length(text) - MASTODON_LIMIT
    if overflow > 0:
        title = title[: max(0, len(title) - overflow - 1)].rstrip() + "…"
        text = build()
    return text, summary


def _get_media_description(article: dict, summary: str, tags: str) -> str:
    """
    Generate ALT text for media from article metadata.
    """
    if MEDIA_METADATA_MODE != "on":
        return ""
    
    parts = []
    tag_list = tags.split() if tags else []
    region_tags = [t.lstrip("#") for t in tag_list[:1]]
    if region_tags:
        parts.append(region_tags[0])
    
    title = article.get("title", "")
    if len(title) < 60:
        parts.append(title)
    
    description = " | ".join(parts) if parts else article.get("title", "Article")
    return description[:300]


def publish(
    source: dict,
    article: dict,
    summary: str,
    tags: str,
    image_url: str | None,
) -> str:
    """
    Post to Mastodon. Returns the URL of the published status.
    Image upload failure is non-blocking (logged, post still goes out).
    
    Features (toggleable via env vars):
    - SUMMARY_BUDGET_MODE: dynamic (default) or fixed
    - LINK_LABEL_MODE: dedicate (default) or off
    - MEDIA_METADATA_MODE: on (default) or off
    """
    client = _get_client(source["mastodon_account"])
    emoji = source.get("emoji", "📰")
    title = article["title"]
    link = article["link"]

    status_text, final_summary = _fit_status_text(emoji, title, summary, link, tags)

    media_id = None
    account = source["mastodon_account"]
    if image_url and account not in _media_disabled_accounts:
        try:
            with httpx.Client(timeout=30, follow_redirects=True) as http:
                img_resp = http.get(image_url)
                img_resp.raise_for_status()

            content_type = (img_resp.headers.get("content-type") or "image/jpeg").split(";")[0].strip()
            if not content_type.startswith("image/"):
                raise ValueError(f"Unsupported media content-type: {content_type}")

            filename_ext = content_type.split("/", 1)[1] if "/" in content_type else "jpg"
            media_file = io.BytesIO(img_resp.content)
            media_file.name = f"article.{filename_ext}"

            description = ""
            if MEDIA_METADATA_MODE == "on":
                description = _get_media_description(article, final_summary, tags)

            try:
                media = client.media_post(
                    media_file=media_file,
                    mime_type=content_type,
                    description=description or None,
                )
            except Exception:
                # Fallback for stricter Mastodon deployments: minimal payload only.
                media_file.seek(0)
                media = client.media_post(media_file=media_file, mime_type=content_type)

            media_id = media["id"]
        except Exception as exc:
            msg = str(exc)
            if "outside the authorized scopes" in msg:
                _media_disabled_accounts.add(account)
                log.warning(
                    "Image upload disabled for %s: token is missing write:media scope. "
                    "Create a new token with scopes write:statuses and write:media.",
                    account,
                )
            log.warning("Image upload failed for %s: %s", link, exc)

    post = client.status_post(
        status=status_text,
        media_ids=[media_id] if media_id else None,
        language="en",
        visibility="public",
        # Mastodon de-duplicates on this key for about an hour, which covers a
        # timeout-then-retry where the first request did reach the server.
        idempotency_key=_idempotency_key(account, str(article["guid"])),
    )
    return post["url"]
