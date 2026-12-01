import json
import logging
import os
import re

import httpx

log = logging.getLogger(__name__)

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "gemma4:e4b")
OLLAMA_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", 120))
SUMMARY_PROMPT_MODE = os.environ.get("SUMMARY_PROMPT_MODE", "extended")  # extended or standard

# Major IDP/refugee camps: matched case-insensitively, always tagged with this exact form.
_CAMP_TAGS: dict[str, str] = {
    "kutupalong": "#Kutupalong",
    "kakuma": "#Kakuma",
    "hagadera": "#Hagadera",
    "dagahaley": "#Dagahaley",
    "zaatari": "#Zaatari",
    "pugnido": "#Pugnido",
    "panian": "#Panian",
    "tongogara": "#Tongogara",
}


def inject_camp_tags(text: str, tags: str) -> str:
    """
    Scan article text for known IDP/refugee camp names and append their
    canonical hashtags if not already present in the tag string.
    """
    existing_lower = {t.lstrip("#").lower() for t in tags.split()}
    additions = []
    text_lower = text.lower()
    for name, hashtag in _CAMP_TAGS.items():
        if name not in existing_lower and re.search(r"\b" + name + r"\b", text_lower):
            additions.append(hashtag)
    if not additions:
        return tags
    return (tags + " " + " ".join(additions)).strip()

_PROMPT_TEMPLATE = (
    "You are a social media editor for a humanitarian news feed.\n"
    "{summary_instruction} Then extract specific hashtags.\n"
    "RULES FOR TAGS:\n"
    "- If the article mentions ANY specific country, region, or city, it MUST appear as a hashtag "
    "(e.g. #Sudan #Gaza #Syria #DRC #Haiti #Myanmar #Bangladesh).\n"
    "- Add 1-3 topic hashtags: specific crisis type or sector "
    "(e.g. #cholera #flooding #famine #displacement #WASH #education #malnutrition).\n"
    "- Total 3-6 tags. NO generic tags like #humanitarian #news #charity #crisis #conflict.\n"
    'Output ONLY valid JSON: {{"summary": "...", "tags": ["#Country", "#Topic1", "#Topic2"]}}\n\n'
    "Title: {title}\nContent: {content}"
)


def _summary_instruction() -> str:
    if SUMMARY_PROMPT_MODE == "standard":
        return "Write a self-contained 2-sentence summary of this article using complete sentences only. Do not end with ellipses."
    return "Write a self-contained 3-sentence summary of this article, using up to 150 words if needed while staying concise. Use complete sentences only. Do not end with ellipses."


def generate_post(title: str, content: str) -> tuple[str, str]:
    """
    Call Ollama to generate a summary + hashtags for an article.

    Returns (summary, tags_string).

    Raises httpx.TimeoutException on timeout, Exception on other failures —
    callers are expected to catch these and apply a fallback.
    """
    truncated = content[:800] if len(content) > 800 else content
    prompt = _PROMPT_TEMPLATE.format(
        summary_instruction=_summary_instruction(),
        title=title,
        content=truncated,
    )

    with httpx.Client(timeout=OLLAMA_TIMEOUT) as client:
        resp = client.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            },
        )
        resp.raise_for_status()

    parsed = json.loads(resp.json().get("response", "{}"))

    summary = parsed.get("summary", "").strip()

    raw_tags = parsed.get("tags", [])
    if isinstance(raw_tags, list):
        tags = " ".join(
            t if t.startswith("#") else f"#{t}" for t in raw_tags[:6]
        )
    elif isinstance(raw_tags, str) and raw_tags.strip():
        tags = " ".join(
            t if t.startswith("#") else f"#{t}"
            for t in raw_tags.split()[:6]
        )
    else:
        tags = ""

    return summary, tags
