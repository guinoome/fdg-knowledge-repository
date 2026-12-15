---
document_id: FEIS-QTO-RSCH-0004
title: Takeoff and Markup Platform Build Effort and Token Estimate
status: Estimate - RECOMMENDATION ONLY - REQUIRES FOUNDER DECISION - not build authorization
classification: Planning estimate derived from external benchmarks
owner: FEIS QTO and Drawing Measurement Intelligence; decisions reserved to the FDG Founder
created: 2026-12-16
inputs: FEIS-QTO-RSCH-0002 (PlanSwift), FEIS-QTO-RSCH-0003 (Bluebeam), FEIS-QTO-0008 (L1 blueprint)
change_policy: Additive only; replace figures with measured actuals as work packages complete
---

# FEIS-QTO-RSCH-0004 — Takeoff and Markup Platform Build Effort and Token Estimate

> **Plain-language summary.** If FDG built its own tool similar to PlanSwift (takeoff and estimating) and Bluebeam (markup, review and collaboration) with AI coding agents, about **86 bounded work packages** would be needed and the agents would process roughly **40 to 215 million tokens**, most likely about **95 million**. The **recommended first slice** — FDG's already-defined L1 takeoff blueprint plus automatic scale reading and symbol counting — is about **39 work packages and 20 to 98 million tokens, most likely about 44 million**. These are planning estimates with stated assumptions, not quotes; real usage must replace them as work completes.

## 1. What is being estimated

"Tokens" means everything the coding agents read and write while building: instructions, repository files they read, tool results, test output and code they write, across planning, implementation, testing and review. It does **not** include the tokens a finished product would use at run time (section 6), human review time, or money.

Benchmarks: [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|PlanSwift (FEIS-QTO-RSCH-0002)]], [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|Bluebeam (FEIS-QTO-RSCH-0003)]], [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0001 - OpenTakeoff Benchmark Extraction and FDG Gap Analysis|OpenTakeoff (FEIS-QTO-RSCH-0001)]].

## 2. Calibration evidence (measured, not assumed)

| Measured run | Agents | Tokens processed | Tool calls | Wall time |
|---|---:|---:|---:|---:|
| FAIS-RKA-0303 run r01 review workflow (repository-wide read-and-review, 21 areas, tests, legacy-model tests), 2026-12-14 | 34 | 12,152,938 | 2,133 | 5.3 h |

Derived: about **357,000 tokens per agent** and about **5,700 tokens per tool call**. That run was reading-heavy review, not building. Building packages read less of the repository but loop through edit, test and fix cycles, so the per-package figures below are set higher than the per-agent review figure.

## 3. Model (assumptions are explicit)

- **Unit of work:** one bounded FPJIS work package = read context → implement → run tests → one independent review → fix (FAIS-SSA-1001 Red–Green–Regression for defects).
- **Tokens per package (assumption):** low **0.4 M** (small, clean, first-time-right), typical **0.9 M**, high **2.0 M** (retries, browser testing, review rework). Output tokens are typically a small share (about 3–8%); most volume is context re-read and cache reads.
- **Overhead:** **+25%** for integration across packages, adversarial verification, documentation and knowledge return to GitHub.
- **Reuse credit:** FDG already holds the QTO contracts (FEIS-QTO-0001 to 0011) and an L1 blueprint ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0008 - L1 Exist First Implementation Blueprint|FEIS-QTO-0008]]), which removes most design tokens. Existing code is small (the [[Projects/Active/FDG QTO BOQ Estimate Toolkit/README|QTO BOQ Estimate Toolkit]] has about 165 lines of engine and UI code; [[Projects/Active/FDG Construction Lifecycle Workspace/README|Lifecycle Workspace]] about 4,100; [[Projects/Active/FDG Construction Management Professional Toolkit/README|Management Pro]] about 2,700), so **no code-reuse credit is applied** to the drawing viewer and measurement engine.

## 4. Scope tiers and package counts (FDG's breakdown, a proposal)

### Tier 1 — Takeoff-to-estimate core (PlanSwift-like; matches FEIS-QTO-0008 L1) — 30 packages

| Component | Packages |
|---|---:|
| Plan ingestion and viewer (PDF render, tiling, page index, thumbnails) | 5 |
| Calibration and scale (two-point, verify, multiple scales per page) | 3 |
| Measurement tools (linear, area, count, cutouts, slope, volume, curves) | 6 |
| Conditions, assemblies and estimate (materials, labour, waste, formulas, Philippine BOQ mapping) | 6 |
| Local-first project file, undo/redo, revision overlay | 4 |
| Reports and exports (CSV/XLSX/PDF) | 3 |
| Accuracy benchmark corpus and acceptance tests ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0007 - Benchmark Corpus Accuracy and Acceptance Standard|FEIS-QTO-0007]]) | 3 |

### Tier 2 — AI assistance (Takeoff-BOOST-like) — 20 packages

| Component | Packages |
|---|---:|
| Auto scale (read scale notation and bars; flag unreadable pages) | 2 |
| Auto count (template matching by shape or label; review UI) | 4 |
| Sheet index and callout links (sheet graph, [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0004 - Drawing Intelligence Sheet Graph Symbol and Schedule Extraction|FEIS-QTO-0004]]) | 3 |
| Auto takeoff draft (walls, rooms, openings from a vision model) | 8 |
| Provenance and human review queue ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0002 - Provenance Evidence Review and Human Authority Standard|FEIS-QTO-0002]]) | 3 |

### Tier 3 — Markup, review and collaboration (Bluebeam-like) — 36 packages

| Component | Packages |
|---|---:|
| PDF markup engine (annotation types, saved tool sets, layers, stamps, markup list with columns) | 8 |
| Real-time shared sessions (sync, presence, permissions, offline merge) | 8 |
| Document projects and revisions | 5 |
| Overlay/compare and automated design checks | 4 |
| Punch, RFI and submittal workflows | 4 |
| Agent interface (MCP or equivalent, read-only first) | 3 |
| Security and admin (per-user cloud controls, audit log, offline edition) | 4 |

## 5. Token estimate

| Scope | Packages | Low | Typical | High |
|---|---:|---:|---:|---:|
| Tier 1 | 30 | 12 M | 27 M | 60 M |
| Tier 2 | 20 | 8 M | 18 M | 40 M |
| Tier 3 | 36 | 14 M | 32 M | 72 M |
| Subtotal | 86 | 34 M | 77 M | 172 M |
| **All three tiers, +25% overhead** | 86 | **43 M** | **97 M** | **215 M** |
| **Recommended slice: Tier 1 + auto scale + auto count + review queue (+25%)** | 39 | **20 M** | **44 M** | **98 M** |

Rounded figures; the summary quotes them to two significant digits. Ranges are wide on purpose: the largest swing is retry rate and browser-based UI testing, not code volume.

## 6. Run-time tokens are a separate cost

If the finished product uses a vision language model for auto takeoff, each page costs tokens every time it is processed. As an order of magnitude **[inferred]**: a few thousand tokens per page per pass at standard resolution, so a 100-page plan set with two passes is roughly 0.5–1.5 M tokens; high-resolution tiling of large sheets can multiply that by 5–10×. Auto scale and auto count can be built mostly with deterministic computer vision and OCR, which keeps run-time cost near zero and works offline — a reason to build them first.

## 7. Recommendation (REQUIRES FOUNDER DECISION)

1. **Build the recommended slice only**: FEIS-QTO-0008 L1 plus auto scale, auto count and the provenance review queue, local-first and offline-capable. It is the highest-value, lowest-risk part and is already specified.
2. **Defer auto takeoff** until the FEIS-QTO-0007 benchmark corpus exists, so its accuracy can be measured on Philippine drawings rather than taken from vendor claims.
3. **Defer Tier 3**; Bluebeam-style live collaboration is the most expensive part and a crowded market. Use exported review packages first.
4. **Measure actual tokens per package** from the first five packages and replace the assumptions in section 3.

Gates that still apply: FPJIS source-to-build and project-start gates, [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]], [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]], UI P0 skills for any UI package. Nothing here authorizes a build.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS]] → [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|QTO master index]] → this document
