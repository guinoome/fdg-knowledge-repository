# Source register: FEIS Master Plumber Reviewer

The machine-readable register is [`sources.json`](sources.json); the validator checks every question against it. This page explains each source, how far it has been verified, and what it may be used for. Last reviewed: 2026-12-28.

## Rules

- A question may cite only a source listed here.
- A source marked `not_obtained` or `locator_only` can never back a question in a content pack. The validator rejects a pack that tries.
- A question that rests on a law or regulation carries the exact sentence it relies on (`source_quote`). The validator rejects one that does not.
- A question cites a source; it does not copy it. Textbook sources are cited by section and equation only.
- Nothing here is presented as a past board examination question, and nothing implies endorsement by the PRC or the Board.

## Sources

| ID | Type | Source | Edition / date | Verification | May back released questions |
|---|---|---|---|---|---|
| SRC-RA1378 | law | Republic Act No. 1378, the Plumbing Law ([PRC copy](https://www.prc.gov.ph/sites/default/files/Master%20Plumbing%20-%20Board%20Law_0.PDF)) | Approved 18 June 1955 | `verified_primary`: Sections 1–24 read from the PRC-hosted copy, 2026-12-22 | Yes, after technical review |
| SRC-IRR-2024 | regulation | Implementing Rules and Regulations of RA 1378, Board Resolution No. 03, Series of 2024 ([PRC copy](https://www.prc.gov.ph/sites/default/files/Implementing%20Rules%20and%20Regulations%20(IRR)%20of%20R.A%201378_0.pdf)) | Adopted 18 April 2024; effective 19 May 2024 | `verified_primary`: scanned PDF pages 1, 2, 5, 7, 8, 9, 10 and 12 read, 2026-12-22 | Yes, after technical review |
| SRC-PRB-SYLLABI-1995 | regulation | Board of Master Plumbers Resolution No. 1, Series of 1995, Syllabi of Subjects ([PRC copy](https://www.prc.gov.ph/sites/default/files/Board%20of%20Master%20Plumber%20-%20Syllabi_0.pdf)) | Dated 30 January 1995 | `verified_primary`: all seven pages read, 2026-12-22. Whether a later resolution replaced it is not confirmed | Topic choice only |
| SRC-NIST-SP811 | official standard | NIST Special Publication 811, Appendix B.8 conversion factors ([NIST](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8)) | 2008 edition, v3.2 | `verified_primary`: factors for foot, inch, U.S. gallon, foot of water and standard gravity read, 2026-12-22 | Yes |
| SRC-OSX-UP1 | textbook | OpenStax *University Physics Volume 1*, Ch. 14 Fluid Mechanics | Web edition | `verified_secondary`: Sec. 14.1 Eq. 14.4 and Table 14.2, Sec. 14.2 Table 14.3, Sec. 14.5 Eq. 14.13–14.14 | Yes (physics only) |
| SRC-OSX-CP2E | textbook | OpenStax *College Physics 2e* | 2e web edition | `verified_secondary`: Sec. 12.3 Eq. 12.39–12.40, Sec. 7.6 Eq. 7.68, Sec. 13.2 Eq. 13.7 and Table 13.2, Sec. 14.2 Eq. 14.2 and Table 14.1 | Yes (physics only) |
| SRC-OSX-PREALG2E | textbook | OpenStax *Prealgebra 2e* | 2e web edition | `verified_secondary`: Sec. 6.1, 6.2, 9.3 and 9.6 | Yes (arithmetic only) |
| SRC-OSX-CONTMATH | textbook | OpenStax *Contemporary Mathematics* | Web edition | `verified_secondary`: Sec. 6.3 (simple interest), Sec. 6.4 (compound interest) | Yes (arithmetic only) |
| SRC-OSX-FINACC | textbook | OpenStax *Principles of Accounting, Volume 1* | Web edition | `verified_secondary`: Sec. 11.3 Table 11.2 (straight-line depreciation) | Yes (arithmetic only) |
| SRC-OSX-AT2E | textbook | OpenStax *Algebra and Trigonometry 2e* | 2e web edition | `verified_secondary`: Sec. 7.2 (sine) | Yes (arithmetic only) |
| SRC-PRC-PROGRAM-2026-07 | regulation | Program of the July 11-12, 2026 Master Plumbers Licensure Examination ([PRC copy](https://www.prc.gov.ph/sites/default/files/DRAFT%20OF%20THE%20MPLE%20PROGRAM%20FOR%20JULY%202026%20final%20edits.pdf)) | Dated 22 April 2026 | `verified_primary`: schedule read 2026-12-28; the [July 2025](https://www.prc.gov.ph/sites/default/files/042125-%202025%20MPLE%20PROGRAM-final.pdf) and [February 2026](https://www.prc.gov.ph/sites/default/files/112626-FEBRUARY%202026%20MPLE%20PROGRAM-1st%20draft%20-fINAL%20(2).pdf) programmes and the [Davao advisory](https://www.prc.gov.ph/sites/default/files/RA2026/RA%20Master%20Plumber%20Davao%20July%202026.pdf) give the same hours. The PRC file name still says "draft" | Exam hours, order and weights only |
| SRC-RNPCP | code | Revised National Plumbing Code of the Philippines | **Unresolved**: a 1999 code is described by secondary sources; IRR Sec. 3(p) names an "RNCP-2009 edition" | `not_obtained` | **No.** The three questions drafted from it stay in `content/questions/_candidates/` |
| SRC-OWNER-MATERIALS | secondary notes | Owner-supplied review archives (two ZIP files of reviewer notes and reference copies) | Supplied 2026-12-22 | `locator_only` | **Never.** Used only to find topics to check against primary sources |

## Copyright position

- **RA 1378 and the 2024 IRR** are works of the Government of the Philippines. Under RA 8293 Sec. 176 no copyright subsists in them, but prior approval of the issuing office is needed to exploit them for profit. Short verbatim quotes are used for study, with attribution. **Before any paid release, confirm the commercial-use position with counsel** (FLIS-0602).
- **NIST SP 811** is a U.S. Government work. Conversion factors are facts.
- **The OpenStax books** carry open licences that differ by title. The app cites section and equation numbers and reproduces no text or problem, so it does not rely on those licences. Do not paste OpenStax text into questions.
- **The owner's materials** are third-party works whose copyright is held by their authors, or unknown. They are not committed, bundled or reproduced, and no question is presented as coming from them.

## Open items

1. **RNPCP edition.** Identify the edition the Board currently examines on and obtain an authoritative copy. Until then, Plumbing Code questions are limited to RA 1378 and the IRR. Owner: founder, with a licensed Master Plumber.
2. **Number of questions.** The PRC programme does not state it. The Board exam simulation uses all questions the app has for a subject, up to 100.
3. **Official passing rating.** The app's 70% is a practice setting, labelled as such. Confirm the official rule from the IRR or a Board resolution before stating it anywhere.
4. **1995 syllabus.** Now read in full and used to choose topics. Confirm whether the Board has issued a newer one. Topic weights still come from IRR Rule V Sec. 16.
5. **Technical review.** All 123 bundled questions are `ai_checked`. None is `approved`. Only a named, qualified human reviewer can approve, and that approval is recorded in the question's `reviewer` field.
