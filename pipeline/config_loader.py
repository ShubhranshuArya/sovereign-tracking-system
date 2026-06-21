"""Load and parse config/sources.yaml into typed Source objects.

The registry is the single source of truth for WHAT to ingest. Adding a
country or source is a config edit only -- no code change here.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from pipeline import settings


@dataclass
class Source:
    country: str
    event_group: str          # regulation | ministerial | tender | corroboration
    name: str
    display_name: str
    url: str
    trust_tier: str           # A | B
    access_method: str        # pdf | html | html_diff | twitterapi_io
    cadence: str              # daily | on_signal
    language: str
    event_types: list[str] = field(default_factory=list)
    handle: str | None = None
    extraction_anchor: str = ""
    sample_quote: str = ""
    discovery_notes: str = ""

    @property
    def fetch_target(self) -> str:
        """What the fetcher should hit: an X handle or a URL."""
        return self.handle or self.url


# Groups that produce trackable events. "corroboration" is Tier B support only.
EVENT_GROUPS = ("regulation", "ministerial", "tender")


def load_sources(country: str | None = None) -> list[Source]:
    """Return all event-producing sources for a country (default from settings)."""
    country = country or settings.COUNTRY
    with open(settings.SOURCES_FILE, "r", encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)

    if country not in raw:
        raise ValueError(f"Country '{country}' not found in {settings.SOURCES_FILE}")

    block = raw[country]
    sources: list[Source] = []
    for group in EVENT_GROUPS:
        for entry in block.get(group, []) or []:
            sources.append(
                Source(
                    country=country,
                    event_group=group,
                    name=entry["name"],
                    display_name=entry.get("display_name", entry["name"]),
                    url=entry.get("url", ""),
                    trust_tier=entry.get("trust_tier", "A"),
                    access_method=entry.get("access_method", "html"),
                    cadence=entry.get("cadence", "daily"),
                    language=entry.get("language", "ar"),
                    event_types=entry.get("event_types", []),
                    handle=entry.get("handle"),
                    extraction_anchor=entry.get("extraction_anchor", ""),
                    sample_quote=entry.get("sample_quote", ""),
                    discovery_notes=entry.get("discovery_notes", ""),
                )
            )
    return sources
