"""Thin Postgres helpers shared across the pipeline.

Postgres is the system of record AND the QA work queue. The QA worker claims
pending rows with SELECT ... FOR UPDATE SKIP LOCKED so multiple workers never
process the same event, and a crash loses no work.
"""
from __future__ import annotations

import time
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg
from psycopg.rows import dict_row

from pipeline import settings


@contextmanager
def connect(retries: int = 10, delay: float = 2.0) -> Iterator[psycopg.Connection]:
    """Connect with simple retry so services can start before Postgres is ready."""
    last_err: Exception | None = None
    for _ in range(retries):
        try:
            conn = psycopg.connect(settings.postgres_dsn(), row_factory=dict_row)
            try:
                yield conn
            finally:
                conn.close()
            return
        except psycopg.OperationalError as err:  # DB not up yet
            last_err = err
            time.sleep(delay)
    raise RuntimeError(f"Could not connect to Postgres: {last_err}")


def insert_event(conn: psycopg.Connection, event: dict[str, Any]) -> bool:
    """Insert one event. Returns False if it was a duplicate (content_hash).

    Newly inserted events default to qa_status='pending', which the background
    QA worker will pick up.
    """
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO events (
                country, event_type, title_en, summary_en, entities_json,
                effective_date, source_name, source_url, source_quote,
                source_type, trust_tier, language, published_at, content_hash
            ) VALUES (
                %(country)s, %(event_type)s, %(title_en)s, %(summary_en)s,
                %(entities_json)s, %(effective_date)s, %(source_name)s,
                %(source_url)s, %(source_quote)s, %(source_type)s,
                %(trust_tier)s, %(language)s, %(published_at)s, %(content_hash)s
            )
            ON CONFLICT (content_hash) DO NOTHING
            RETURNING id
            """,
            event,
        )
        row = cur.fetchone()
    conn.commit()
    return row is not None


def claim_pending_event(conn: psycopg.Connection) -> dict[str, Any] | None:
    """Atomically claim one pending event for QA (FOR UPDATE SKIP LOCKED)."""
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE events
            SET qa_status = 'checking'
            WHERE id = (
                SELECT id FROM events
                WHERE qa_status = 'pending'
                ORDER BY ingested_at ASC
                FOR UPDATE SKIP LOCKED
                LIMIT 1
            )
            RETURNING id, event_type, title_en, summary_en, entities_json,
                      source_url, source_quote, language
            """
        )
        row = cur.fetchone()
    conn.commit()
    return row


def set_qa_verdict(conn: psycopg.Connection, event_id: int, status: str, reason: str) -> None:
    """Write the QA verdict back. status is 'pass' or 'flagged'."""
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE events
            SET qa_status = %s, qa_reason = %s, qa_checked_at = now()
            WHERE id = %s
            """,
            (status, reason, event_id),
        )
    conn.commit()
