# Country Onboarding Playbook

Repeatable process for adding a new country to the Sovereign Tracker watch list.
After 2–3 countries, onboarding is config-only: fill canonical slots, run verification, shadow test, lock.

## Canonical slots (exist in almost every government)

| Slot | Event type | Typical source | Trust tier | Access method |
|------|------------|----------------|------------|---------------|
| Gazette-equivalent | regulation_change | Official gazette / legal bulletin | A | pdf |
| Legislation portal | regulation_change | Searchable law database | A | html |
| Central bank | regulation_change | Financial sector regulator | A | html |
| Executive office | ministerial_change | Presidency / PM / Cabinet site | A | html |
| Cabinet roster | ministerial_change | Current ministers list page | A | html_diff |
| Official X handles | ministerial_change | Linked from official site | B | twitterapi_io |
| Procurement portal | tender | National e-procurement system | A | html |
| Sector procurement | tender | Health, defence, etc. | A | html |

## 7-step discovery process

```mermaid
flowchart TD
    s1["1. Map event type to legal authority"]
    s2["2. Locate publishing channel"]
    s3["3. Authenticity check"]
    s4["4. Determine access method + cadence"]
    s5["5. Capture extraction anchor"]
    s6["6. Record in sources.yaml"]
    s7["7. 7-day shadow test, then LOCK"]
    s1 --> s2 --> s3 --> s4 --> s5 --> s6 --> s7
```

### Step 1 — Map event type to legal authority

Ask: *Who is legally required to publish this event?*

| Event | Question to answer |
|-------|-------------------|
| regulation_change | Which body publishes laws/decrees into the official gazette? |
| ministerial_change | Who issues appointment decrees (president, PM, monarch)? |
| tender | Which authority runs the national procurement portal? |

Record the authority name and its legal mandate (one sentence).

### Step 2 — Locate the publishing channel

Find the authority's actual output channel:

- Official gazette PDF index or RSS
- Government portal with searchable legislation
- Cabinet roster / ministers page
- National e-procurement portal
- Official X/Facebook account linked from the authority's website

Prefer channels on `.gov` / `.gov.<cc>` domains or domains explicitly linked from government sites.

### Step 3 — Authenticity check (must pass all three)

A source is **not locked** until it passes:

1. **Official domain** — URL is on a government domain or explicitly linked from one.
2. **Cross-reference** — at least 2 independent references confirm the source (wire agency, legal database, Wikipedia with citation, TRACE e-Gov, another gov portal).
3. **X verification** (if applicable) — handle is linked from the official website footer/header, or carries the org verified badge.

Record pass/fail and references in `docs/verification/<country>-verification-log.md`.

### Step 4 — Determine access method + cadence

| Access method | When to use | Cadence |
|---------------|-------------|---------|
| `pdf` | Gazette issues published as PDF | daily |
| `html` | Web pages, listing portals, circulars | daily |
| `html_diff` | Roster pages where change = diff vs last snapshot | daily |
| `rss` | Feed available (rare for gov sites) | daily |
| `twitterapi_io` | Official X handles | on_signal |

**Egypt-specific techniques (locked):**
- Regulations: poll gazette PDF index daily; enrich via ELP.
- Ministerial: snapshot SIS Cabinet Lineup daily + diff; watch Presidency decrees + X on_signal.
- Tenders: poll EONEPS listing pages daily.

### Step 5 — Capture extraction anchor

For each source, record:

- Where in the document/page the event sits (header, table row, listing card).
- A **verbatim sample quote** from a real item (proves the source is live and parseable).
- Which fields the LLM extractor must pull (decree number, minister name, tender ref, etc.).

### Step 6 — Record in sources.yaml

1. Copy `config/sources.template.yaml` block.
2. Fill all canonical slots for the country.
3. Set `status: draft`.
4. Add per-source metadata: `trust_tier`, `access_method`, `cadence`, `extraction_anchor`, `verify_refs`, `discovery_notes`.

The config file **is** the process record. No separate wiki needed.

### Step 7 — 7-day shadow test, then LOCK

Run the shadow test procedure (`docs/verification/shadow-test-checklist.md`):

- Poll each source daily for 7 days without publishing to the dashboard.
- Log: items fetched, items extracted, items with valid `source_quote`, false positives.
- Pass criteria: >= 95% of extracted items have a valid verbatim quote; zero false positives from Tier A sources.
- On pass: set `status: locked` in `sources.yaml` and record `locked_at` date.

## Country record (one-page summary)

Create `docs/countries/<country>.md` with:

```markdown
# <Country> — Country Record

- Country code: <ISO2>
- Languages: <langs>
- Onboarded: <date>
- Status: draft | shadow_testing | locked

## Canonical slots filled
- [x] Gazette-equivalent: <name> (<url>)
- [x] Legislation portal: <name> (<url>)
- [x] Central bank: <name> (<url>) — or N/A
- [x] Executive office: <name> (<url>)
- [x] Cabinet roster: <name> (<url>)
- [x] Official X: <handles>
- [x] Procurement portal: <name> (<url>)

## Detection techniques
- regulation_change: <technique>
- ministerial_change: <technique>
- tender: <technique>

## Deviations from template
- <anything country-specific, e.g. language, PDF-only gazette, no X account for central bank>

## Shadow test result
- Start: <date>
- End: <date>
- Pass: yes/no
- Notes: <observations>
```

## Adding country #2, #3 (generalization)

After Egypt, the pattern is:

1. Copy `sources.template.yaml` → new country block.
2. Fill 3–4 canonical slots (gazette, executive, procurement — minimum).
3. Run steps 3–7.
4. **No code changes** — only config + verification docs.

Differences between countries (language, PDF vs HTML, RSS availability) are already captured by `access_method` and `language` fields; the poller handles them generically.

## Files involved

| File | Purpose |
|------|---------|
| `config/sources.yaml` | Locked source registry with technique metadata |
| `config/sources.template.yaml` | Blank template for new countries |
| `docs/playbooks/country-onboarding-playbook.md` | This document |
| `docs/verification/<country>-verification-log.md` | Authenticity check records |
| `docs/verification/shadow-test-checklist.md` | 7-day shadow test procedure |
| `docs/countries/<country>.md` | One-page country record |
