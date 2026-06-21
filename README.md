# Sovereign Tracker — Egypt (Phase 1 Prototype)

Tracks **ministerial changes**, **regulation changes**, and **tenders** for Egypt
from authoritative public sources. AI is used narrowly (extraction + automated
QA); the runtime path is deterministic. Local deployment, Postgres as the system
of record.

> Architecture is locked for this phase. See the plan in `.cursor/plans/`.

## Principles

- **Factual by sourcing, not by review.** Only authoritative sources are ingested; no human-in-the-loop.
- **Every event carries a `source_url` + verbatim `source_quote`.** No quote, no event.
- **AI builds and verifies; deterministic code runs.** No LLM in the scheduled hot path.
- **Scale by config, not rewrite.** Add a country by editing `config/sources.yaml`.

## Architecture

```
config/sources.yaml
        |
        v
   Cron Poller  --(Firecrawl / twitterapi.io)-->  Raw Store (raw/pending)
        |                                              |
        |                                              v
        |                                       LLM Extractor (JSON mode)
        |                                              |
        |                                  store event (qa_status=pending)
        |                                              v
        |                                          Postgres  <----+
        |                                              |           |
        |                          Background QA Worker (parallel) |
        |                          claims pending -> pass/flagged --+
        v
   Streamlit Dashboard  (3 feeds, source link + quote + QA badge)
```

The **Background QA Worker** runs in parallel and never blocks ingestion or
display. Postgres acts as the work queue (`FOR UPDATE SKIP LOCKED`), so a crash
loses no work. The flag-rate is the live reliability metric.

## Components

| Path | Role |
|------|------|
| `config/sources.yaml` | Locked authoritative source registry (what to ingest) |
| `config/sources.template.yaml` | Blank template for onboarding a new country |
| `pipeline/poller.py` | Deterministic fetch + dedupe + raw store |
| `pipeline/extractor.py` | LLM extraction (JSON contract); enforces mandatory quote |
| `pipeline/judge.py` | Background per-event QA worker |
| `dashboard/app.py` | Streamlit dashboard |
| `db/schema.sql` | `events` table (system of record) |
| `raw/` | Raw store (gitignored; replayable) |

## Quick start (local, no API keys)

The default `LLM_PROVIDER=mock` runs the entire pipeline end-to-end with no API
key or cost — useful to validate wiring and the dashboard.

```bash
cp .env.example .env
docker compose up --build
```

Then open the dashboard at http://localhost:8501

What happens:
- `poller` fetches each Egypt source (plain HTTP fallback when no Firecrawl key) and writes raw records.
- `extractor` turns raw records into structured events (mock LLM) and stores them as `qa_status=pending`.
- `qa_worker` immediately verifies each event and flips it to `pass`/`flagged`.
- `dashboard` shows the three feeds with QA badges.

## Going live (real data + real extraction)

Edit `.env`:

```ini
LLM_PROVIDER=openai
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o-mini
JUDGE_MODEL=gpt-4o-mini
FIRECRAWL_API_KEY=fc-...        # better scraping of gov sites / PDFs
TWITTERAPI_IO_API_KEY=...       # Tier B X handles (optional)
```

`LLM_PROVIDER` accepts any OpenAI-compatible endpoint via `LLM_BASE_URL`, so the
model is swappable without code changes.

## Database

The schema auto-loads on first `docker compose up` (mounted into Postgres init).
To inspect:

```bash
docker compose exec db psql -U tracker -d sovereign -c "SELECT event_type, qa_status, count(*) FROM events GROUP BY 1,2;"
```

## Adding a new country

1. Copy the `config/sources.template.yaml` block into `config/sources.yaml`.
2. Follow `docs/playbooks/country-onboarding-playbook.md` (7-step process).
3. Set `COUNTRY=<slug>` in `.env`.
4. No code changes — config only.

## Out of scope this phase

More than one country at a time, human review, vector DB/RAG, multi-agent
orchestration, cloud deploy/queues, and alerting beyond the dashboard. See the
plan for the full locked scope and scale path.
