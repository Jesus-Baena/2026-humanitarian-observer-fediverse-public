import logging

import httpx
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)


def extract_og_tags(
    url: str, timeout: int = 20
) -> tuple[str | None, str | None]:
    """
    Fetch article page and extract og:description and og:image.
    Returns (description, image_url). Both None on any failure (non-blocking).
    """
    try:
        with httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": "HumanitarianObserverBot/1.0 (+https://humanitarian.observer)"},
        ) as client:
            resp = client.get(url)
            resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "lxml")

        og_desc = soup.find("meta", property="og:description")
        og_img = soup.find("meta", property="og:image")

        description = (og_desc.get("content", "") if og_desc else "").strip() or None
        image_url = (og_img.get("content", "") if og_img else "").strip() or None

        return description, image_url

    except Exception as exc:
        log.warning("OG extraction failed for %s: %s", url, exc)
        return None, None
