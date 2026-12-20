"""Central settings loaded from environment (.env).

Keeps every module reading the same config so behavior is predictable.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# --- Postgres ---
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "db")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "sovereign")
POSTGRES_USER = os.getenv("POSTGRES_USER", "tracker")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "tracker")


def postgres_dsn() -> str:
    return (
        f"host={POSTGRES_HOST} port={POSTGRES_PORT} dbname={POSTGRES_DB} "
        f"user={POSTGRES_USER} password={POSTGRES_PASSWORD}"
    )


# --- LLM (swappable, OpenAI-compatible) ---
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "mock").lower()
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
JUDGE_MODEL = os.getenv("JUDGE_MODEL", LLM_MODEL)

# --- Firecrawl ---
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
FIRECRAWL_BASE_URL = os.getenv("FIRECRAWL_BASE_URL", "https://api.firecrawl.dev")

# --- X timeline providers (separate keys) ---
SORSA_API_KEY = os.getenv("SORSA_API_KEY", "").strip()
TWITTERAPI_IO_API_KEY = os.getenv("TWITTERAPI_IO_API_KEY", "")

# --- Pipeline behavior ---
COUNTRY = os.getenv("COUNTRY", "egypt")
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "86400"))
QA_POLL_INTERVAL_SECONDS = int(os.getenv("QA_POLL_INTERVAL_SECONDS", "10"))

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_STORE_DIR = Path(os.getenv("RAW_STORE_DIR", str(PROJECT_ROOT / "raw")))
SOURCES_FILE = PROJECT_ROOT / "config" / "sources.yaml"
