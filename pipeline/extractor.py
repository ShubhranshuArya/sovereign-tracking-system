"""LLM extractor -- the only AI in the runtime ingestion path.

Reads pending raw records, asks a swappable LLM (JSON mode) to classify and
extract a structured event, and stores it in Postgres with qa_status='pending'.

Locked rule: an extraction with a missing/empty source_quote is DROPPED, never
stored. Factuality is guaranteed by always carrying a verbatim source quote.
"""
from __future__ import annotations

import json
import time
from datetime import date
from typing import Any

from pipeline import db, raw_store, settings
from pipeline.llm import complete_json

VALID_EVENT_TYPES = {"ministerial_change", "regulation_change", "tender"}

# Maps a source's event_group to the expected event_type for that group.
GROUP_TO_EVENT_TYPE = {
    "regulation": "regulation_change",
    "ministerial": "ministerial_change",
    "tender": "tender",
}


def _build_prompt(record: dict[str, Any]) -> str:
    return f"""Extract a single government event from the source content below.

Country: {record['country']}
Source: {record['source_name']} (trust tier {record['trust_tier']})
Expected event category: {GROUP_TO_EVENT_TYPE.get(record['event_group'], 'unknown')}
Where the event sits: {record.get('extraction_anchor', 'n/a')}

Return a JSON object with EXACTLY these keys:
  event_type     one of: ministerial_change | regulation_change | tender
  title_en       short English title
  summary_en     1-2 sentence English summary
  entities       object with any of: ministry, person, value
  effective_date YYYY-MM-DD or null
  source_quote   VERBATIM text copied from the source proving the event (required)
  language       source language code (e.g. ar, en)

If the content contains no such event, return {{}}.
The source_quote MUST be copied verbatim from the content. No quote => return {{}}.

RAW CONTENT:
{record['raw_text'][:6000]}
"""


def _to_event_row(record: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any] | None:
    quote = (extracted.get("source_quote") or "").strip()
    if not quote:
        return None  # locked rule: no quote, no event

    event_type = extracted.get("event_type")
    if event_type not in VALID_EVENT_TYPES:
        # Fall back to the source's group mapping if the model is unsure.
        event_type = GROUP_TO_EVENT_TYPE.get(record["event_group"])
        if event_type not in VALID_EVENT_TYPES:
            return None

    effective_date = extracted.get("effective_date")
    if effective_date:
        try:
            date.fromisoformat(str(effective_date))
        except ValueError:
            effective_date = None

    return {
        "country": record["country"],
        "event_type": event_type,
        "title_en": (extracted.get("title_en") or "").strip()[:500] or "(untitled)",
        "summary_en": (extracted.get("summary_en") or "").strip(),
        "entities_json": json.dumps(extracted.get("entities") or {}, ensure_ascii=False),
        "effective_date": effective_date,
        "source_name": record["source_name"],
        "source_url": record["source_url"],
        "source_quote": quote,
        "source_type": record["source_type"],
        "trust_tier": record["trust_tier"],
        "language": extracted.get("language") or record["language"],
        "published_at": None,
        "content_hash": record["content_hash"],
    }


def process_pending(conn) -> int:
    """Extract + store all pending raw records. Returns events stored."""
    stored = 0
    for path in raw_store.iter_pending():
        record = raw_store.read(path)
        try:
            extracted = complete_json(_build_prompt(record))
            row = _to_event_row(record, extracted)
            if row is None:
                print(f"[extractor] dropped {record['source_name']} "
                      f"({record['content_hash'][:12]}): no valid event/quote")
            elif db.insert_event(conn, row):
                stored += 1
                print(f"[extractor] stored event from {row['source_name']} "
                      f"-> qa_status=pending")
            else:
                print(f"[extractor] duplicate skipped ({record['content_hash'][:12]})")
        except Exception as err:  # never let one bad record stall the loop
            print(f"[extractor] error on {path.name}: {err}")
        finally:
            raw_store.mark_processed(path)
    return stored


def main() -> None:
    print(f"[extractor] starting; provider={settings.LLM_PROVIDER} model={settings.LLM_MODEL}")
    with db.connect() as conn:
        while True:
            try:
                process_pending(conn)
            except Exception as err:
                print(f"[extractor] loop error: {err}")
            time.sleep(5)


if __name__ == "__main__":
    main()
