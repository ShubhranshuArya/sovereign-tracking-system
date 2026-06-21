"""Deterministic cron poller.

Reads config/sources.yaml, fetches each source, dedupes by content hash, and
writes raw content to the raw store BEFORE any processing. No LLM here -- this
loop is fully deterministic and safe to run on a fixed schedule.
"""
from __future__ import annotations

import time

from pipeline import settings
from pipeline.config_loader import Source, load_sources
from pipeline.fetchers import fetch
from pipeline import raw_store


def poll_once() -> int:
    """Run one full pass over all sources. Returns count of new raw records."""
    sources = load_sources(settings.COUNTRY)
    new_records = 0
    for source in sources:
        new_records += _poll_source(source)
    print(f"[poller] pass complete: {new_records} new raw record(s)")
    return new_records


def _poll_source(source: Source) -> int:
    raw_text = fetch(source)
    if not raw_text:
        return 0

    chash = raw_store.content_hash(source.name, raw_text)
    if raw_store.already_seen(chash):
        return 0

    raw_store.write_pending(
        {
            "content_hash": chash,
            "country": source.country,
            "event_group": source.event_group,
            "source_name": source.name,
            "source_url": source.url,
            "source_type": source.access_method,
            "trust_tier": source.trust_tier,
            "language": source.language,
            "extraction_anchor": source.extraction_anchor,
            "raw_text": raw_text,
        }
    )
    print(f"[poller] stored raw from {source.name} ({chash[:12]})")
    return 1


def main() -> None:
    print(f"[poller] starting; country={settings.COUNTRY} "
          f"interval={settings.POLL_INTERVAL_SECONDS}s")
    while True:
        try:
            poll_once()
        except Exception as err:  # keep the loop alive
            print(f"[poller] error: {err}")
        time.sleep(settings.POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
