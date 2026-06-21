"""Sovereign Tracker ingestion pipeline (Phase 1).

Deterministic runtime: poller -> raw store -> extractor -> Postgres.
A background QA worker verifies stored events in parallel.
"""
