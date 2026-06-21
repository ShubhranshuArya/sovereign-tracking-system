"""Fetchers turn a Source into raw text/markdown.

Routing by access_method:
  - pdf / html / html_diff -> Firecrawl (falls back to plain httpx if no key)
  - twitterapi_io          -> twitterapi.io REST (skipped if no key)

No LLM here. This is the deterministic ingestion edge.
"""
from __future__ import annotations

import httpx

from pipeline import settings
from pipeline.config_loader import Source

_TIMEOUT = httpx.Timeout(30.0)


def fetch(source: Source) -> str | None:
    """Return raw content for a source, or None if it could not be fetched."""
    if source.access_method == "twitterapi_io":
        return _fetch_twitter(source)
    return _fetch_web(source)


def _fetch_web(source: Source) -> str | None:
    if settings.FIRECRAWL_API_KEY:
        return _fetch_firecrawl(source.url)
    return _fetch_plain(source.url)


def _fetch_firecrawl(url: str) -> str | None:
    """Scrape a URL/PDF to clean markdown via Firecrawl."""
    try:
        resp = httpx.post(
            f"{settings.FIRECRAWL_BASE_URL}/v1/scrape",
            headers={"Authorization": f"Bearer {settings.FIRECRAWL_API_KEY}"},
            json={"url": url, "formats": ["markdown"]},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", {}).get("markdown") or None
    except (httpx.HTTPError, ValueError) as err:
        print(f"[fetch] Firecrawl failed for {url}: {err}")
        return None


def _fetch_plain(url: str) -> str | None:
    """Fallback: plain HTTP GET. Keeps the pipeline runnable without Firecrawl."""
    try:
        resp = httpx.get(
            url,
            timeout=_TIMEOUT,
            follow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0 (SovereignTracker/1.0)"},
        )
        resp.raise_for_status()
        return resp.text
    except httpx.HTTPError as err:
        print(f"[fetch] plain GET failed for {url}: {err}")
        return None


def _fetch_twitter(source: Source) -> str | None:
    """Fetch recent posts for an official handle via twitterapi.io."""
    if not settings.TWITTERAPI_IO_API_KEY:
        print(f"[fetch] no twitterapi.io key; skipping {source.handle}")
        return None
    handle = (source.handle or "").lstrip("@")
    try:
        resp = httpx.get(
            "https://api.twitterapi.io/twitter/user/last_tweets",
            headers={"X-API-Key": settings.TWITTERAPI_IO_API_KEY},
            params={"userName": handle},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        tweets = data.get("data", {}).get("tweets") or data.get("tweets") or []
        texts = [t.get("text", "") for t in tweets if t.get("text")]
        return "\n\n".join(texts) or None
    except (httpx.HTTPError, ValueError) as err:
        print(f"[fetch] twitterapi.io failed for {handle}: {err}")
        return None
