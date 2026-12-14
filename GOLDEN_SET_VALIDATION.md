# Golden Dataset Validation Report

**Date**: 2026-12-14
**Status**: Source validation BLOCKED — pdfplumber not available
**Dataset**: `golden_set.csv` (10 claims)

---

## Structural Validation (Complete ✅)

| Check | Result |
|-------|--------|
| 10 rows present | ✅ |
| Unique IDs (G01-G10) | ✅ |
| Valid labels (supported/refuted/not_enough_info) | ✅ |
| Source references present | ✅ |
| in_docs boolean flag | ✅ |

---

## Source Validation (Blocked ❌)

**Blocker**: `pdfplumber` module not installed in virtual environment.
**Policy**: Per user instructions — do not install dependencies; defer to Day 4.
**Impact**: Cannot verify G01-G07 against actual PDF page content. Cannot confirm G08-G10 are genuinely insufficient within the two PDFs.

---

## Claims Requiring Validation

| ID | Claim | Label | Source Ref | PDF | Page (1-indexed) | Validation Needed |
|----|-------|-------|------------|-----|------------------|-------------------|
| G01 | SRM IST B.Sc. Regulations 2018 prescribe a four-year programme. | supported | demo1.pdf page 6 | demo1.pdf | 6 | Verify "four-year programme" text exists |
| G02 | SRM IST B.Sc. Regulations 2018 prescribe 75% minimum attendance in theory and practical separately. | supported | demo1.pdf page 8 | demo1.pdf | 8 | Verify "75% minimum attendance" text exists |
| G03 | The SRM AP 2024 handbook describes a 100-acre campus. | supported | demo2.pdf page 11 | demo2.pdf | 11 | Verify "100-acre campus" text exists |
| G04 | The SRM AP 2024 handbook states that the library uses RFID technology. | supported | demo2.pdf page 21 | demo2.pdf | 21 | Verify "RFID technology" text exists |
| G05 | Hindi is the prescribed medium of instruction under SRM IST B.Sc. Regulations 2018. | refuted | demo1.pdf page 7 | demo1.pdf | 7 | Verify Hindi is NOT prescribed medium |
| G06 | The compulsory internship under SRM IST B.Sc. Regulations 2018 lasts six months. | refuted | demo1.pdf page 17 | demo1.pdf | 17 | Verify internship duration ≠ 6 months |
| G07 | The SRM AP 2024 handbook permits ragging on campus. | refuted | demo2.pdf page 37 | demo2.pdf | 37 | Verify ragging is prohibited, not permitted |
| G08 | SRM AP had exactly 8500 enrolled students on December 1 2026. | not_enough_info | Both PDFs | demo1.pdf, demo2.pdf | N/A | Confirm not in either PDF |
| G09 | SRM IST admitted exactly 120 Medical Imaging Technology students in 2025. | not_enough_info | Both PDFs | demo1.pdf, demo2.pdf | N/A | Confirm not in either PDF |
| G10 | SRM AP library issued exactly 5000 books in November 2026. | not_enough_info | Both PDFs | demo1.pdf, demo2.pdf | N/A | Confirm not in either PDF |

---

## Action Required

**Day 4** (Evidence Collection day):
1. Install PDF parsing library (pdfplumber or PyMuPDF) during ingestion implementation
2. Extract text from demo1.pdf (pages 6, 7, 8, 17) and demo2.pdf (pages 11, 21, 37)
3. Verify each claim against actual page content
4. **Do not silently change expected labels** — report discrepancies if found
5. Distinguish printed page numbers from PDF page indices (0-indexed vs 1-indexed)
6. Update this report with validation results

---

## Notes

- PDF files exist at `data/demo1.pdf` and `data/demo2.pdf`
- Page references in golden_set.csv use 1-indexed page numbers (human-readable)
- PDF libraries typically use 0-indexed page access
- Validation must check both printed page numbers (if visible in PDF) and PDF indices