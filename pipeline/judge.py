"""Background QA worker.

Runs continuously and in parallel with ingestion. As soon as the extractor
stores an event (qa_status='pending'), this worker claims it, asks a cheaper
LLM (JSON mode) whether the extracted fields are actually supported by the
verbatim source_quote, and writes back 'pass' or 'flagged'.

Design guarantees:
  - Strictly off the critical path: storage/dashboard never wait on QA.
  - Postgres is the queue (FOR UPDATE SKIP LOCKED). A crash loses no work --
    'pending' rows are simply claimed again on restart.
  - The flag-rate is the live reliability metric (replaces human review).
"""
from __future__ import annotations

import json
import time
from typing import Any

from pipeline import db, settings
from pipeline.llm import complete_json


def _build_judge_prompt(event: dict[str, Any]) -> str:
    entities = event.get("entities_json")
    if isinstance(entities, (dict, list)):
        entities = json.dumps(entities, ensure_ascii=False)
    return f"""You are a QA judge verifying an extracted government event against
its source quote. Decide if the extraction is faithfully supported by the quote.

VERDICT task. Return JSON: {{"verdict": "pass" | "flagged", "reason": "<short>"}}.
Flag if the title/summary/entities claim something the quote does not support,
or if the quote is empty or irrelevant.

event_type:   {event.get('event_type')}
title_en:     {event.get('title_en')}
summary_en:   {event.get('summary_en')}
entities:     {entities}
language:     {event.get('language')}
source_url:   {event.get('source_url')}
source_quote: "{event.get('source_quote')}"
"""


def judge_one(conn) -> bool:
    """Claim and judge a single pending event. Returns True if one was processed."""
    event = db.claim_pending_event(conn)
    if event is None:
        return False

    try:
        result = complete_json(_build_judge_prompt(event), model=settings.JUDGE_MODEL)
        verdict = result.get("verdict")
        reason = (result.get("reason") or "")[:500]
        if verdict not in {"pass", "flagged"}:
            verdict, reason = "flagged", f"invalid verdict from judge: {verdict!r}"
    except Exception as err:
        # On judge failure, flag for visibility rather than silently passing.
        verdict, reason = "flagged", f"judge error: {err}"

    db.set_qa_verdict(conn, event["id"], verdict, reason)
    print(f"[qa] event {event['id']} -> {verdict} ({reason[:60]})")
    return True


def main() -> None:
    print(f"[qa] background worker starting; model={settings.JUDGE_MODEL} "
          f"poll={settings.QA_POLL_INTERVAL_SECONDS}s")
    with db.connect() as conn:
        while True:
            try:
                # Drain all currently-pending events, then idle briefly.
                processed_any = False
                while judge_one(conn):
                    processed_any = True
                if not processed_any:
                    time.sleep(settings.QA_POLL_INTERVAL_SECONDS)
            except Exception as err:
                print(f"[qa] loop error: {err}")
                time.sleep(settings.QA_POLL_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
