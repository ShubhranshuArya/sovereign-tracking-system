-- Sovereign Tracker — Postgres schema (Phase 1)
-- Single append-only events table is the system of record.
-- qa_status lifecycle is driven by the background QA worker:
--   pending -> checking -> pass | flagged

CREATE TABLE IF NOT EXISTS events (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    country         TEXT        NOT NULL DEFAULT 'egypt',
    event_type      TEXT        NOT NULL
                    CHECK (event_type IN ('ministerial_change', 'regulation_change', 'tender')),
    title_en        TEXT        NOT NULL,
    summary_en      TEXT,
    entities_json   JSONB       NOT NULL DEFAULT '{}'::jsonb,
    effective_date  DATE,

    -- Provenance: every event MUST carry a source URL + verbatim quote.
    source_name     TEXT        NOT NULL,
    source_url      TEXT        NOT NULL,
    source_quote    TEXT        NOT NULL,
    source_type     TEXT        NOT NULL,          -- pdf | html | html_diff | twitterapi_io
    trust_tier      TEXT        NOT NULL DEFAULT 'A' CHECK (trust_tier IN ('A', 'B')),
    language        TEXT        NOT NULL DEFAULT 'ar',

    published_at    TIMESTAMPTZ,
    ingested_at     TIMESTAMPTZ NOT NULL DEFAULT now(),

    content_hash    TEXT        NOT NULL UNIQUE,    -- dedupe key

    -- QA lifecycle (background worker)
    qa_status       TEXT        NOT NULL DEFAULT 'pending'
                    CHECK (qa_status IN ('pending', 'checking', 'pass', 'flagged')),
    qa_reason       TEXT,
    qa_checked_at   TIMESTAMPTZ
);

-- Dashboard reads: filter by type, country, date, qa_status; order by recency.
CREATE INDEX IF NOT EXISTS idx_events_type        ON events (event_type);
CREATE INDEX IF NOT EXISTS idx_events_country      ON events (country);
CREATE INDEX IF NOT EXISTS idx_events_ingested_at  ON events (ingested_at DESC);
CREATE INDEX IF NOT EXISTS idx_events_effective    ON events (effective_date DESC);

-- QA worker hot path: quickly find rows still needing a verdict.
CREATE INDEX IF NOT EXISTS idx_events_qa_pending
    ON events (ingested_at)
    WHERE qa_status = 'pending';
