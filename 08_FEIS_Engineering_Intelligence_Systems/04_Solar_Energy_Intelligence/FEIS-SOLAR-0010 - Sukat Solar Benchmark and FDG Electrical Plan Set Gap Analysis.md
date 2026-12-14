---
id: FEIS-SOLAR-0010
title: Sukat Solar Benchmark and FDG Electrical Plan Set Gap Analysis
status: Research Source Analysis / Proposed Backlog (not approved scope)
classification: External Product Benchmark, Derived Recommendations
owner: FEIS Solar Energy Intelligence
created: 2026-12-14
depends_on: FEIS-SOLAR-0003, FEIS-SOLAR-0009
change_policy: Additive only; preserve all existing FDG Solar knowledge
---

# FEIS-SOLAR-0010 — Sukat Solar Benchmark and FDG Electrical Plan Set Gap Analysis

## 1. Purpose, source and honesty limits

Sukat Solar is a Philippine Windows app (Microsoft Store, publisher "Rolly Cruz", made by "Engr. Rolly") that turns one solar design into an electrical plan set, a bill of materials and a customer proposal. It is a direct local peer of FDG Solar Visayas. This document records what it publicly claims and what FDG could add.

**What "reverse engineer" meant here.** Only public material was used: the Microsoft Store listing text and its 8 store screenshots (read 2026-12-14). The app was **not downloaded, installed, run or decompiled**. Downloading and unpacking someone else's licensed binary needs their licence terms and the user's consent, and is not needed to decide what to build. Everything below is therefore a **claim from marketing material**, not verified behaviour. Sukat's formulas, price data, templates, drawing code and wording are not copied and must not be; FDG builds its own from the Philippine Electrical Code and manufacturer datasheets.

Source: [Sukat Solar on Microsoft Store](https://apps.microsoft.com/detail/9p3xkr9m6v0g?hl=en-PH). A web search found no other public documentation, reviews or website for it.

## 2. What Sukat claims

| Area | Public claim |
|---|---|
| Plan set | A CAD-style plan set from the design, with the installer's own title block, saved as one A3 PDF "ready for the engineer to review, sign and seal". 6 sheets: **E-1** general notes, specifications and calculations; **E-2** PV wiring diagram with wire sizes, breakers and surge protection; **E-3** single-line diagram and schedules; **S-1 to S-3** mounting sheets (rails, L-feet, clamps, PV layout, stringing). Screenshots also name an **M-03** PV layout sheet drawn from the roof. |
| Sizing | From the electric bill, kWh use, budget, roof area or system size. Grid-tie and hybrid, 1-phase and 3-phase. "Early estimate" panel (system kWp, quotation total, savings, payback) stays visible while designing. |
| Usage input | Monthly bill and when power is used (home / business / 24 h), day/night split, net-metering switch, battery purpose (backup only / backup + night use). |
| Roof | Draw on the satellite map by tapping corners; guides keep edges straight and corners at 90°; dimensions shown on each edge; pick face, direction and pitch. |
| Offline | Sun hours for the site built in; works offline except the map and sync. |
| Equipment | Brand catalogue plus "add your own panel, 48 V battery or inverter from its datasheet". |
| Design checks | String sizing, DC/AC ratio, inverter max PV input, battery sizing, cable length and voltage drop (flagged "estimated"), checked as you choose, with Philippine Electrical Code references. A "Design checks" list shows Passed / Needs review items. |
| Review screen | System size, annual production, energy covered, performance ratio, day energy balance chart, itemised estimated losses (heat, soiling, inverter, cable, etc.). |
| BOM | Complete: PV and AC cables, breakers, surge protection, raceways, grounding, mounting; **priced from the user's own price list**; user can add items; one-click Excel export; per-line PEC reference and include/exclude tick. |
| Proposal | Branded customer proposal (logo, cover photo, savings, payback, timeline, payment terms), PDF; VAT on/off; "Total only" vs itemised view; themes. |
| Projects | Project list with status (Draft / In progress / Design ready / Proposal ready), totals, search, Equipment library, Price list. Workflow rail: Project setup → Energy use → Site & roof → System size → Components → Review → BOM → Drawings → Proposal → Done. |
| Platform | Windows + Android, optional account with on-device encryption before sync, deleted projects restorable for 30 days. |
| Commercial | 60-minute free trial with watermarked exports; paid licence per PC, sold by Messenger + GCash/bank transfer. |
| Own disclaimer | "Design aid. Ratings, cable sizes and quantities must be checked, and the final plans signed and sealed by a licensed PEE." |

## 3. Comparison with FDG Solar Visayas (REV 3.9.0)

Status: **Have** = in FDG now. **Partial** = exists, narrower. **Gap** = not in FDG.

| Capability | FDG today | Verdict |
|---|---|---|
| Size from bill / kWh | Calculator from bill, load profile, hybrid / off-grid / grid-tie | Have |
| 1- and 3-phase | `auto-phase` (1 or 3-phase options) | Have |
| Roof on satellite, auto-layout | Rooftop Designer: auto-detect, hand trace, auto-fit, obstructions, shade, Esri and Google imagery | Have; arguably ahead (shade, orientation yield) |
| Edge dimension labels and 90° snap while tracing | Scale bar and measure tool only | **Partial** |
| Single-line diagram | Real SLD page with breakers, SPD, ATS, 8-slot site-photo page, printed from the BOM | Have |
| PV wiring diagram (wire sizes, per-string breakers) as its own sheet | SLD only; BOM carries breaker and MC4 lines | **Gap** |
| E-1 general notes, specifications and calculations sheet | None | **Gap** |
| Mounting sheets (rails, L-feet, clamps, stringing) | Panel layout on the roof only; no rail/clamp quantities | **Gap** |
| Title block with company details, sheet numbers, A3 PDF set | Quote/SLD documents are A4 with a footer, no drawing title block | **Gap** |
| Engineer sign-and-seal block | None | **Gap** (needs a licensed PEE, see §6) |
| Cable size and voltage-drop calculation | A few references only; wire sizing is not calculated per run | **Gap** |
| String sizing against Voc/Vmp temperature limits, DC/AC ratio, MPPT current | String count and max-PV caps exist (`INVERTER-MAX-PV-SPEC-REGISTER`); Voc-at-low-temperature check is thin | **Partial** |
| Live design-check list (Passed / Needs review) | A few warnings (roof vs BOM, commercial duplicates) | **Partial** |
| Custom panel / battery / inverter from a datasheet | Hardware DB edits exist; no guided "add from datasheet" form with validation | **Partial** |
| BOM priced from the user's own price list | Yes (hardware DB, editable prices) | Have |
| Excel export of the BOM | None (0 matches for Excel/CSV export in `index.html`) | **Gap** |
| BOM lines carry PEC reference and include/exclude tick | Lines exist; PEC reference per line is not shown | **Partial** |
| Branded proposal PDF, VAT toggle, total-only vs itemised | Full quote, proposal, portfolio, turnover, job order PDFs; branding and VAT options | Have; FDG has more document types |
| Day energy balance chart, itemised loss table | 24-hour energy flow and bar chart (3.9.0 scenarios); no itemised loss table | **Partial** |
| Project list with status and totals | Quote history with status and workflow strip | **Partial** (no pipeline totals view) |
| Offline, Android | Offline-first web app + signed Android app with OTA updates | Have |
| Deleted items restorable | Quote history has a trash/restore path | Have |
| Encrypted cross-device sync | Optional history sync exists; end-to-end encryption not verified | Not verified |
| Built-in site sun hours | `FDG_PEAK_SUN_HOURS = 4.5` fixed for all sites | **Partial** (site-specific PSH would improve yield) |

## 4. Recommended additions, in order

Each item is a proposal, not approved scope. All keep the existing engine and use the Philippine Electrical Code and manufacturer datasheets as authority, not Sukat.

| # | Addition | Why | Effort | Notes |
|---|---|---|---|---|
| 1 | **Electrical plan set (A3 PDF)**: E-1 notes and calculations, E-2 PV wiring diagram, E-3 SLD and schedules, S-1 to S-3 mounting | The thing you asked for; it is the one deliverable FDG cannot produce today and installers need for permits | Large | Reuse `buildSLD`, `readSLDConfig` and the Rooftop Designer layout. Build E-3 first (the SLD exists), then E-2, then E-1. |
| 2 | **Title block + sheet index** on every drawing | Required to look like a permit set; also fixes the "document footer" duplication | Small | Fields: project, client, address, drawn by, date, sheet no., revision. Draw from `release.json` for the revision. |
| 3 | **Cable and voltage-drop calculator** (DC string, DC battery, AC) | Makes E-2 and the BOM cable lines defensible; Sukat flags this as "estimated" until routing lengths are known | Medium | Length defaults from the roof layout plus manual override. Show the formula and the PEC clause. |
| 4 | **String sizing checks** (Voc at lowest site temperature, Vmp at highest, Isc, MPPT window, DC/AC ratio) with Pass / Needs review | Most common reason a design fails inspection | Medium | Extends `INVERTER-MAX-PV-SPEC-REGISTER`; use the module's temperature coefficients. |
| 5 | **Design Checks panel** | Same one list for the System Design screen, the BOM and the plan set | Small | Reads item 4 and the existing roof-vs-BOM warning. |
| 6 | **Mounting quantities** (rails, L-feet, clamps) from the roof layout | Removes hand counting and feeds the BOM | Medium | Needs real rail and clamp datasheet spacing per mount type. |
| 7 | **BOM Excel export** | Cheap, installers ask for it | Small | Offline `.csv` first; `.xlsx` needs a library. |
| 8 | **Add equipment from datasheet** form | Lets staff add new panels and inverters without code | Small | Validate Voc, Isc, Vmp, Imp, max PV input; refuse incomplete entries. |
| 9 | **Edge dimension labels and 90° snap** in the Rooftop Designer | Better roof tracing accuracy | Small | |
| 10 | **Site sun hours by city** | Better yield than a flat 4.5 h | Small | Needs a vetted source and a stated margin, not a guess. |

## 5. What not to copy

- Their drawings, sheet layouts, notes text, catalogue and price data, screenshots or branding.
- Their licensing model (per-PC licence, Messenger sales); FDG is an internal tool.
- Any claim that the output is "ready to sign and seal". FDG should produce drawings that a licensed PEE reviews.

## 6. Risks and open questions

1. **Professional authority.** Plan sets for permits are signed and sealed by a licensed Professional Electrical Engineer. FDG output must carry a clear **"FOR ELECTRICAL ENGINEER REVIEW — NOT AN APPROVED DESIGN"** stamp on every sheet (founder wording, 2026-12-14) and a blank review/sign/seal block; FDG does not sign or seal. Engineering acceptance is a human gate (see the FDG P0 rules).
2. **PEC edition and local utility rules** (VECO, CEBECO, MORE Power, etc.) vary; each rule used in checks must name its clause and edition.
3. **Duplicate source of truth already in FDG.** The BOM electrical items are generated in two separate functions, `openJobOrder` and `generateDoc` in `index.html`, with copies of the same hard-coded logic (breaker basis, cable lines). In 3.9.0 only one was updated to 14.5 A; the other still used 14 A. The two now agree on the breaker (20 A), but the duplication is the real risk for a plan set, because a drawing, a BOM and a job order must show the same breakers and cables. Build the plan set on **one** shared electrical-design function and make both BOM paths call it.
4. **Unverified claims.** Every Sukat capability above is from its marketing page. Some may behave differently, or be limited, in the product.
5. **Next verification step** if wanted: install the free 60-minute trial on a test PC, with the user's consent, and compare outputs with a known project, keeping notes of behaviour only (not data or assets).

## 7. Suggested first work package

Item 2 + the shared electrical-design function from risk 3, then E-3 as an A3 sheet with title block. It reuses the existing SLD, fixes the duplication, and gives a visible deliverable before the larger E-1/E-2 and mounting work.

## 8. Implementation status (added 2026-12-14)

Work package 1 is built in the working tree of `guinoome/Libo-WiFi` (`dev/unified-platform`), **uncommitted and unreleased**: shared electrical design basis (`FDGElec`), A3 frame and title block with the engineer-review stamp and a blank review block, and sheet **E-3** (single-line diagram, schedule, notes). Cable sizing, E-1, E-2 and S-1 to S-3 are **not** done. Verification and open items are in `docs/FDG-SOLAR-PLAN-SET-ADDENDUM.md` in that repository. No engineer has reviewed the output.

**Update, same day — work package 2 (plan set v1.0.0), also uncommitted and unreleased:**
- The set now has six A3 sheets:
  - E-0: cover, codes, sheet index and check summary.
  - E-1: notes, legend and abbreviations.
  - E-2: string wiring diagram and string calculation.
  - E-3: single-line diagram, redrawn with the full hybrid AC topology.
  - E-4: protective-device, conductor/voltage-drop and equipment schedules, plus the design checks.
  - S-1: array layout from the Rooftop Designer, proposed stringing and mounting quantities.
- Every sheet has a zoned border, a drawing number and a revision table.
- New calculations:
  - string Voc/Vmp at design temperatures, checked against the inverter's DC data;
  - resistive voltage drop.
- Conductor **ampacity is still not selected**: sizes not quoted in the BOM remain "TBS" for the electrical engineer.
- Inverter DC data are blank until entered, so those checks read INPUT REQUIRED, never an assumed pass.
- The checks raise four findings on current BOM rules, for the owner to decide:
  - end clamps are fixed at 4;
  - the ATS and relay are quoted on every system type;
  - spare AC breakers are quoted on grid-tie and off-grid systems;
  - CB-GRID and the MDP are not in the BOM.
- Test evidence is in the same addendum ("Work package 2").
- Still no engineer review.
