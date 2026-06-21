# Shadow Test Checklist

7-day shadow test procedure run before locking any country's sources.
During shadow testing, the pipeline fetches and extracts but does **not** publish to the dashboard.

## Prerequisites

- Country block exists in `config/sources.yaml` with `status: draft`
- All sources pass authenticity checks (`docs/verification/<country>-verification-log.md`)
- Poller and extractor are configured (or run manually for the test period)

## Test setup

1. Set `status: shadow_testing` in `config/sources.yaml`.
2. Record start date in `docs/countries/<country>.md`.
3. Create a shadow log file: `docs/verification/<country>-shadow-log.md`.

## Daily checklist (repeat for 7 days)

For each source in the country block:

- [ ] Poller successfully fetched content (no HTTP errors / timeouts)
- [ ] Raw content saved to raw store with content hash
- [ ] Extractor produced structured JSON for new items
- [ ] Every extracted item has non-empty `source_url`
- [ ] Every extracted item has verbatim `source_quote` matching the source
- [ ] No duplicate events (content hash dedupe working)
- [ ] Tier B items are not published without a Tier A match (if corroboration rule applies)

Record per day in the shadow log:

```markdown
## Day N — YYYY-MM-DD

| Source | Fetched | Extracted | Valid quote | False positive | Notes |
|--------|---------|-----------|-------------|----------------|-------|
| official_gazette | 1 | 3 | 3 | 0 | |
| ... | | | | | |
```

## Pass criteria

| Metric | Threshold |
|--------|-----------|
| Fetch success rate | >= 90% of scheduled polls per source |
| Quote validity | >= 95% of extracted items have verbatim `source_quote` |
| False positives (Tier A) | 0 |
| Missed known events | 0 (compare against manual spot-check of 1 known recent event per type) |

## Spot-check (once during the 7 days)

Manually verify the pipeline caught at least one real event per event type:

| Event type | Known recent event to verify | Source expected |
|------------|------------------------------|-----------------|
| regulation_change | Any recent gazette decree | official_gazette or ELP |
| ministerial_change | Recent cabinet member in SIS roster | sis_cabinet_lineup |
| tender | Any open tender on EONEPS | eprocurement_eoneps |

## On pass

1. Set `status: locked` in `config/sources.yaml`.
2. Set `locked_at: <date>` at country level.
3. Record pass/fail and notes in `docs/countries/<country>.md`.
4. Archive shadow log.

## On fail

1. Keep `status: draft`.
2. Document failure reason in shadow log.
3. Fix source config (URL, access_method, extraction_anchor) or poller.
4. Restart 7-day test from Day 1.

## Egypt shadow test

| Field | Value |
|-------|-------|
| Status | ready_for_shadow_testing |
| Start date | TBD (when poller is built) |
| End date | TBD |
| Pass | pending |

Egypt sources are verified and locked in config. Shadow test runs once the ingestion pipeline is operational.
See `docs/countries/egypt.md` for the country record.
