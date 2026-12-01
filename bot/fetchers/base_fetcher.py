from abc import ABC, abstractmethod


class BaseFetcher(ABC):
    """
    Interface for all source fetchers.

    Each fetcher.fetch() returns a list of normalised article dicts with keys:
        guid, title, link, source_name, source_feed,
        body, image_url, published_at, mastodon_account

    Deduplication and DB persistence are handled by the caller (main.py).
    """

    @abstractmethod
    def fetch(self, source: dict) -> list[dict]:
        """Fetch from source and return list of normalised article dicts."""
        raise NotImplementedError
