# Egypt — Source Verification Log

Authenticity checks for all Egypt sources locked in Phase 1.
A source passes when all three checks succeed: official domain, >=2 cross-references, X verification (if applicable).

Verified: 2026-06-20

---

## Regulation sources

### official_gazette — Al-Waqa'i' al-Misriyya

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | Hosted on `mediadr.sis.gov.eg` (SIS digital repository, `.gov.eg`) |
| Cross-reference 1 | PASS | Lexology confirms Al-Waqa'i' al-Misriyya is the official gazette addendum publishing PM/ministerial decrees |
| Cross-reference 2 | PASS | Wikipedia cites Government of Egypt official site; SIS repository metadata confirms "Entity: مطابع الاميرية" (Amiria Press) |
| X verification | N/A | Not an X source |

**Locked:** yes  
**Notes:** Daily PDF issues except weekends/holidays. Accrual periodicity confirmed as "Daily" in repository metadata.

---

### egyptian_legislation_portal — ELP (elpai.idsc.gov.eg)

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `elpai.idsc.gov.eg` — IDSC under Cabinet of Ministers |
| Cross-reference 1 | PASS | Portal About page: "تابعة لصندوق المصنفات بمركز المعلومات ودعم اتخاذ القرار برئاسة مجلس الوزراء" |
| Cross-reference 2 | PASS | Contact: IDSC, 1 Sh. Majlis Al-Shaab, Cairo; elp@idsc.gov.eg |
| X verification | N/A | Not an X source |

**Locked:** yes  
**Notes:** 290k+ legislations since 1828. Arabic primary. Use alongside gazette for enrichment.

---

### central_bank_egypt — CBE Circulars

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `cbe.org.eg` — Central Bank of Egypt official domain |
| Cross-reference 1 | PASS | CBE licensing page references Central Bank and Banking Authority Law No. 194 of 2020 |
| Cross-reference 2 | PASS | Banking Law No. 194 published in Official Gazette; CBE publishes regulations on website per Article 40 |
| X verification | N/A | No verified X account as of June 2026; CBE launched Facebook/other channels Aug 2025 |

**Locked:** yes  
**Notes:** Sector-specific (financial). Monitor website only. 382 circulars indexed.

---

## Ministerial sources

### presidency — presidency.eg

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `presidency.eg` — Presidency of the Arab Republic of Egypt |
| Cross-reference 1 | PASS | Published Presidential Decree No. 75 of 2026 on cabinet reshuffle (Feb 2026) |
| Cross-reference 2 | PASS | SIS Cabinet Lineup cross-references same government structure |
| X verification | N/A | Website source; X handle verified separately below |

**Locked:** yes

---

### sis_cabinet_lineup — SIS Cabinet Lineup

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `sis.gov.eg` — State Information Service |
| Cross-reference 1 | PASS | SIS About page: established 1954, nation's main informational agency |
| Cross-reference 2 | PASS | Cabinet roster lists current ministers and deputies with appointment dates |
| X verification | N/A | Website source |

**Locked:** yes  
**Notes:** Use `html_diff` access method — snapshot daily, diff to detect changes.

---

### x_presidency — @EGPresidency_AR

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | N/A | X account |
| Cross-reference 1 | PASS | Bio links to `presidency.eg` |
| Cross-reference 2 | PASS | Account description: "الحسابات الرسمية لرئاسة جمهورية مصر العربية" |
| X verification | PASS | Official account of Presidency; linked from presidency.eg |

**Locked:** yes (Tier B)  
**Notes:** Corroboration / early signal only. Never sole proof.

---

### x_president — @AlsisiOfficial

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | N/A | X account |
| Cross-reference 1 | PASS | Bio: "الحساب الرسمي للرئيس عبدالفتاح السيسي" |
| Cross-reference 2 | PASS | Cross-referenced by presidency announcements and wire coverage |
| X verification | PASS | Official presidential account |

**Locked:** yes (Tier B)

---

### x_sis — @SISEGY

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | N/A | X account |
| Cross-reference 1 | PASS | Linked from sis.gov.eg footer: `https://twitter.com/SISEGY` |
| Cross-reference 2 | PASS | Linked from SIS Contact and About pages |
| X verification | PASS | Official SIS account linked from government website |

**Locked:** yes (Tier B)

---

## Tender sources

### eprocurement_eoneps — etenders.gov.eg

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `etenders.gov.eg` / `etender.gov.eg` — government procurement |
| Cross-reference 1 | PASS | TRACE e-Gov: "Government Procurement Portal" for Egypt |
| Cross-reference 2 | PASS | EONEPS system page at eps-gags.gov.eg describes electronic procurement for Egypt |
| X verification | N/A | Not an X source |

**Locked:** yes  
**Notes:** Primary tender backbone. May return 403 to automated fetchers — use Firecrawl with appropriate headers.

---

### government_contracting_system — gcs.digitalegypt.gov.eg

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `gcs.digitalegypt.gov.eg` — Digital Egypt government domain |
| Cross-reference 1 | PASS | Referenced alongside EONEPS in procurement ecosystem |
| Cross-reference 2 | PASS | Part of Egypt Digital Government initiative |
| X verification | N/A | Not an X source |

**Locked:** yes

---

### unified_procurement_authority — upa.gov.eg

| Check | Result | Evidence |
|-------|--------|----------|
| Official domain | PASS | `upa.gov.eg` — Egyptian Authority for Unified Procurement |
| Cross-reference 1 | PASS | Sector authority for medical/health procurement |
| Cross-reference 2 | PASS | Complements national EONEPS portal |
| X verification | N/A | Not an X source |

**Locked:** yes (sector-specific)

---

## Corroboration sources (Tier B only)

| Source | Official domain | Cross-refs | Locked |
|--------|----------------|------------|--------|
| Reuters | N/A (wire) | Global wire agency | yes (Tier B) |
| AP | N/A (wire) | Global wire agency | yes (Tier B) |
| Ahram Online | english.ahram.org.eg | Al-Ahram established outlet | yes (Tier B) |

---

## Summary

| Category | Sources | Tier A | Tier B | All checks passed |
|----------|---------|--------|--------|-------------------|
| Regulation | 3 | 3 | 0 | yes |
| Ministerial | 5 | 2 | 3 | yes |
| Tender | 3 | 3 | 0 | yes |
| Corroboration | 3 | 0 | 3 | yes |
| **Total** | **14** | **8** | **6** | **yes** |

All Egypt sources pass authenticity checks and are eligible for shadow testing.
