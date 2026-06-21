# Egypt — Country Record

One-page summary for Egypt onboarding. Canonical slots filled and sources locked in config.

## Metadata

| Field | Value |
|-------|-------|
| Country code | EG |
| Languages | ar, en |
| Onboarded | 2026-06-20 |
| Status | locked (sources verified; shadow test pending pipeline) |
| Config | `config/sources.yaml` → `egypt` block |

## Canonical slots filled

- [x] **Gazette-equivalent:** Al-Waqa'i' al-Misriyya — https://mediadr.sis.gov.eg/handle/123456789/313/discover
- [x] **Legislation portal:** Egyptian Legislation Portal (ELP) — https://elpai.idsc.gov.eg/
- [x] **Central bank:** Central Bank of Egypt — https://www.cbe.org.eg/en/laws-regulations/regulations/circulars
- [x] **Executive office:** Presidency of Egypt — https://www.presidency.eg/en/
- [x] **Cabinet roster:** SIS Cabinet Lineup — https://sis.gov.eg/section/2575/1140?lang=en-us
- [x] **Official X:** @EGPresidency_AR, @AlsisiOfficial, @SISEGY
- [x] **Procurement portal:** EONEPS — https://etenders.gov.eg
- [x] **Sector procurement:** Unified Procurement Authority — https://upa.gov.eg

## Detection techniques

| Event type | Technique | Cadence | Primary source |
|------------|-----------|---------|----------------|
| regulation_change | Poll gazette PDF index; each new decree = event. ELP for enrichment/lookup. | daily | official_gazette |
| ministerial_change | (a) Snapshot SIS Cabinet Lineup + diff vs previous. (b) Watch Presidency decrees + X handles for announcements. | daily + on_signal | sis_cabinet_lineup + presidency |
| tender | Poll EONEPS listing pages; each new notice = event. | daily | eprocurement_eoneps |

## Source counts

| Tier | Count | Role |
|------|-------|------|
| A (authoritative) | 8 | Sufficient alone to publish events |
| B (corroboration) | 6 | Early signal / confirmation only |

## Deviations from template

- Gazette hosted on SIS digital repository (`mediadr.sis.gov.eg`), not a standalone gazette domain.
- CBE has no verified X account — website-only monitoring for financial regulations.
- EONEPS may block direct HTTP (403) — use Firecrawl for fetch.
- Arabic is primary language for most Tier A sources; extractor must translate to English.
- Ministerial detection uses `html_diff` on SIS roster (unique to Egypt's well-maintained lineup page).

## Verification

- Authenticity log: `docs/verification/egypt-verification-log.md`
- All 14 sources pass official domain + cross-reference checks.
- X handles verified via links from official government websites.

## Shadow test

| Field | Value |
|-------|-------|
| Status | pending (awaits poller/extractor pipeline) |
| Procedure | `docs/verification/shadow-test-checklist.md` |
| Expected start | When ingestion pipeline is built |
| Pass criteria | >= 95% quote validity, 0 Tier A false positives |

## Adding the next country

1. Copy `config/sources.template.yaml` block.
2. Run 7-step playbook: `docs/playbooks/country-onboarding-playbook.md`
3. Create `docs/countries/<country>.md` and `docs/verification/<country>-verification-log.md`
4. No code changes — config only.
