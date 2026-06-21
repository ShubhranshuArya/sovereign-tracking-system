"""Swappable LLM client (OpenAI-compatible) with a deterministic mock.

The provider is selected by LLM_PROVIDER. Because every caller depends only on
the JSON contract -- not the provider -- models can be swapped freely.

Set LLM_PROVIDER=mock to run the whole system locally with no API key/cost:
the mock produces a structured event deterministically from the raw text so the
end-to-end flow (poll -> extract -> store -> QA -> dashboard) is demoable.
"""
from __future__ import annotations

import json
from typing import Any

from pipeline import settings


def _openai_client():
    from openai import OpenAI

    return OpenAI(api_key=settings.LLM_API_KEY, base_url=settings.LLM_BASE_URL)


def complete_json(prompt: str, model: str | None = None) -> dict[str, Any]:
    """Return a parsed JSON object from the model (JSON mode enforced)."""
    if settings.LLM_PROVIDER == "mock":
        return _mock_complete_json(prompt)

    client = _openai_client()
    resp = client.chat.completions.create(
        model=model or settings.LLM_MODEL,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise extraction engine for government public "
                    "data. Respond ONLY with a single valid JSON object."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0,
    )
    content = resp.choices[0].message.content or "{}"
    return json.loads(content)


# --------------------------------------------------------------------------
# Mock provider: deterministic, offline, good enough to exercise the pipeline.
# --------------------------------------------------------------------------
def _mock_complete_json(prompt: str) -> dict[str, Any]:
    is_judge = "VERDICT" in prompt or "judge" in prompt.lower()
    if is_judge:
        # Mock judge: pass when a non-empty quote is present in the payload.
        passed = '"source_quote": ""' not in prompt and "source_quote" in prompt
        return {
            "verdict": "pass" if passed else "flagged",
            "reason": "mock: quote present" if passed else "mock: missing quote",
        }

    # Mock extractor: pull the first meaningful line as the quote/title.
    raw = _extract_raw_text_block(prompt)
    line = next((ln.strip() for ln in raw.splitlines() if ln.strip()), "")
    if not line:
        return {}
    return {
        "event_type": _guess_event_type(prompt),
        "title_en": line[:160],
        "summary_en": line[:400],
        "entities": {},
        "effective_date": None,
        "source_quote": line[:300],
        "language": "ar",
    }


def _extract_raw_text_block(prompt: str) -> str:
    marker = "RAW CONTENT:"
    if marker in prompt:
        return prompt.split(marker, 1)[1]
    return prompt


def _guess_event_type(prompt: str) -> str:
    low = prompt.lower()
    if "tender" in low or "procurement" in low:
        return "tender"
    if "minister" in low or "cabinet" in low or "decree" in low:
        return "ministerial_change"
    return "regulation_change"
