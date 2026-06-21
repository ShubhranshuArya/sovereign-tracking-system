"""Filesystem raw store.

Layout:
  raw/pending/<content_hash>.json    -- fetched, awaiting extraction
  raw/processed/<content_hash>.json  -- extraction attempted

Persisting raw content before processing makes the pipeline replayable: we can
re-run extraction without re-fetching (and without re-spending scrape credits).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline import settings

_PENDING = settings.RAW_STORE_DIR / "pending"
_PROCESSED = settings.RAW_STORE_DIR / "processed"


def _ensure_dirs() -> None:
    _PENDING.mkdir(parents=True, exist_ok=True)
    _PROCESSED.mkdir(parents=True, exist_ok=True)


def content_hash(source_name: str, raw_text: str) -> str:
    return hashlib.sha256(f"{source_name}\n{raw_text}".encode("utf-8")).hexdigest()


def already_seen(chash: str) -> bool:
    return (_PENDING / f"{chash}.json").exists() or (_PROCESSED / f"{chash}.json").exists()


def write_pending(record: dict[str, Any]) -> Path:
    _ensure_dirs()
    record.setdefault("fetched_at", datetime.now(timezone.utc).isoformat())
    path = _PENDING / f"{record['content_hash']}.json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(record, fh, ensure_ascii=False, indent=2)
    return path


def iter_pending() -> list[Path]:
    _ensure_dirs()
    return sorted(_PENDING.glob("*.json"))


def read(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def mark_processed(path: Path) -> None:
    _ensure_dirs()
    path.rename(_PROCESSED / path.name)
