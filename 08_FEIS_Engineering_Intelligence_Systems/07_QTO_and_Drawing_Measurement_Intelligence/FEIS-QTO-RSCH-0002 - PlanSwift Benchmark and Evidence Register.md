---
document_id: FEIS-QTO-RSCH-0002
title: PlanSwift Benchmark and Evidence Register
status: Research Benchmark - Public Information Only - Not Build Authorization
classification: External product benchmark (public-information functional analysis)
owner: FEIS QTO and Drawing Measurement Intelligence
created: 2026-12-16
capture_date: 2026-12-16
source_scope: Public pages of https://www.planswift.com/ (home, pricing, features, four AI feature pages, estimating, about, PlanSwift-vs-Bluebeam comparison, sitemaps)
change_policy: Additive only; extends FEIS-QTO-RSCH-0001; no source code, assets or copy imported
---

# FEIS-QTO-RSCH-0002 — PlanSwift Benchmark and Evidence Register

> **Plain-language summary.** PlanSwift is a long-established Windows desktop program that lets an estimator measure quantities directly on drawings (point and click) and turns those measurements into a priced estimate at the same time, through reusable "assemblies" of material and labour. Its newer AI suite ("Takeoff BOOST") drafts a first-pass takeoff, counts repeated symbols, reads drawing scales and links sheets. For FEIS the value is the **workflow and the human-control rules**, which FDG's QTO standards already require; the AI claims are vendor claims that FDG must not treat as accuracy evidence.

## 1. Purpose, labels and boundary

Benchmark for the FEIS QTO branch ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|QTO master index]]), in the same series as [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0001 - OpenTakeoff Benchmark Extraction and FDG Gap Analysis|FEIS-QTO-RSCH-0001 (OpenTakeoff)]] and companion to [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|FEIS-QTO-RSCH-0003 (Bluebeam)]]. The build-effort and token estimate is in [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0004 - Takeoff and Markup Platform Build Effort and Token Estimate|FEIS-QTO-RSCH-0004]].

Labels: **[observed]** stated on a public PlanSwift page; **[inferred]** reasoned, not stated; **[unknown]** needs the product, a trial or the vendor. Vendor statements are claims, not verified performance. **Method: functional and architectural analysis of public pages only**: no download, no trial account, no install, no decompilation, no traffic interception. The end-user licence (effective 2026-04-21, read 2026-12-27) bars reverse engineering, decompiling and disassembling the software; nothing in this register came from the software. The owner's Acceptable Use Policy (read the same day) bars using its services or documentation to develop a competing product, and automated requests beyond what a person does in a browser. `robots.txt` sets a 10-second crawl delay, which was respected (about 12 fetches).

## 2. Product at a glance

| Item | Finding | Label |
|---|---|---|
| Owner | ConstructConnect (PlanSwift founded 2007, joined ConstructConnect 2018); the same company makes On-Screen Takeoff and "Project Intelligence" | observed (/about) |
| Platform | Windows 10 and 11 desktop | observed (/features) |
| Plan formats | PDF, DWG, DXF, JPG, TIFF/TIF, PLN | observed |
| Users claim | "41,000+ estimators" on most pages; "43,000+" on the pricing page | vendor claims, not checked |
| Ratings shown | 4.7 Google, 4.4 G2 | vendor-displayed |
| Trades | "25+ trades"; 13 plugin/starter packs listed (painting, masonry, GC, site utility, commercial roofing, EarthWork Pro, concrete, a siding manufacturer package, flooring, finish carpentry, electrical, drywall & framing, siding) | observed (sitemap, /estimating) |

## 3. Pricing and packaging [observed: /pricing, /features]

| Plan | Price | Includes |
|---|---|---|
| Free trial | $0 for 14 days, no card, **no auto-charge at the end** | Full Core including all AI tools |
| Essential | $2,000 per year, first seat; $1,500 per extra seat | Takeoff + estimating, assemblies, Auto Count, Auto Scale, Auto Bookmark, priority support, 2 hours of 1-on-1 training |
| Core | $3,000 per year, first seat; $2,500 per extra seat | Everything in Essential plus **Auto Takeoff** (unlimited) |
| Trade starter packs | $149 each, optional 14-day trial | Prebuilt templates and assemblies |

Annual subscription covers updates and support ("always on the latest version"). The AI suite is the price lever between tiers. [observed]

## 4. Functional model

### 4.1 Core loop (the part worth learning from)

1. **Plans in** (PDF/CAD/images), organised into page folders; invert and crop for clutter.
2. **Scale** set per page, including **multiple scales on one page**.
3. **Measure** with point-and-click tools: area, linear, segment, count, slope, volume, curved areas; grid and joist tools for framing; **cutout tool subtracts openings** automatically; **single-click takeoff** applies multi-condition takeoff at once.
4. **Price while measuring**: drag a material/labour/waste **assembly** onto a takeoff and the estimate updates as you measure; custom formulas, parts and labour-unit libraries, templates, material pricing.
5. **Review and compare**: plan overlay and revision comparison; annotations and markups.
6. **Out**: report designer; export to PDF, Excel, CSV, XML, HTML; **live Excel link** (cells update as takeoff changes) and **Excel-initiated takeoff**; bid proposal generation.

### 4.2 Takeoff BOOST (AI) [observed; all are vendor claims]

| Tool | What it does | Built-in control |
|---|---|---|
| **Auto Takeoff** (Core only) | Reads a plan page and drafts walls, wall types, footprint and net areas, ceilings, windows, doors and fixtures "when the plan provides the information"; results grouped by condition; runs in the background; output is ordinary editable takeoff items; presets; vendor speed claims "under a minute" and "up to 5 pages in as little as 30 seconds" | User must confirm page scale first; results must be reviewed |
| **Auto Count** | User boxes one symbol; matches by **shape, label text or both**; up to **10 pages per run**; sends to a new or existing takeoff item | Review and edit matches |
| **Auto Scale** | Detects scale bars, scale notation and reference markers; applies to selected pages or the whole set | **Flags pages without a readable scale instead of guessing** |
| **Auto Bookmark** | Builds bookmarks and navigation links between plan pages and detail sheets | — |

Every AI page carries the same rule: results come from AI and **the user is responsible for verifying them before use in an estimate**. [observed]

## 5. Inferred architecture

[inferred] Single-user desktop application with a local project file holding pages, scales, takeoff items and an estimate tree (folders → items → assemblies → parts with formulas); a plugin system that ships data packs (assemblies, templates) and some trade logic (EarthWork Pro); Excel integration through a live link. AI tools run as background jobs that return standard takeoff objects, which suggests an AI service (local or cloud — **[unknown]**) feeding the same object model as manual tools. Where AI inference runs, what data leaves the PC, and the accuracy method are **[unknown]**.

## 6. What FEIS should take, and what already exists

| PlanSwift pattern | FEIS anchor (existing) | Action |
|---|---|---|
| Calibrated, multi-scale measurement with cutouts | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0001 - Measurement Calibration Geometry and Quantity Data Contract|FEIS-QTO-0001]] | **REUSE** — confirm cutouts and multi-scale viewports are in the geometry contract |
| AI output as ordinary editable items; user verifies; unreadable scale flagged, never guessed | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0002 - Provenance Evidence Review and Human Authority Standard|FEIS-QTO-0002]] | **REUSE** — PlanSwift's rule matches FDG's; FDG adds provenance per quantity |
| Price-while-measuring assemblies feeding a bid | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0006 - Construction OS BOQ Cost Procurement Progress and Billing Integration Contract|FEIS-QTO-0006]], [[Projects/Active/FDG QTO BOQ Estimate Toolkit/README|QTO BOQ Estimate Toolkit]] | **EXTEND** — add an assembly concept (material + labour + waste per measured unit) mapped to Philippine BOQ items |
| Symbol counting by shape or label; sheet bookmarks and callout links | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0004 - Drawing Intelligence Sheet Graph Symbol and Schedule Extraction|FEIS-QTO-0004]] | **REUSE** — FDG's sheet graph already covers this; Auto Bookmark is a sheet-graph feature |
| Trade plugins and starter packs | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0005 - Multidiscipline QTO Semantics and Trade Capability Profiles|FEIS-QTO-0005]] | **EXTEND** — trade capability profiles can carry assembly packs |
| Revision overlay and compare | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0010 - Scope Requirement Coverage RFI and Revision Control Standard|FEIS-QTO-0010]] | **REUSE** |
| AI speed claims | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0007 - Benchmark Corpus Accuracy and Acceptance Standard|FEIS-QTO-0007]] | **Do not adopt as evidence** — any FDG AI takeoff must pass the FDG benchmark corpus, not a vendor speed claim |
| Live Excel link | FDG local-first export ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0003 - Agent Neutral QTO Adapter and Local First Runtime|FEIS-QTO-0003]]) | **ADAPT** — prefer stable CSV/XLSX export first; live link is costly and Windows-bound |
| Trial without card and no auto-charge | [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] | **REUSE** as the consumer-trust reference model |

**Do not copy** PlanSwift names (including "Takeoff BOOST"), copy, screenshots, plugin data or assemblies. Where FDG can differ: local-first, agent-neutral, provenance on every quantity. PlanSwift's public pages describe a Windows desktop product; they do not describe how its AI works inside, or provenance for each quantity.

## 7. Open questions ([unknown])

1. Where AI inference runs and what plan data leaves the computer.
2. Measured accuracy of Auto Takeoff and Auto Count on Philippine drawings (hand-drafted, scanned, mixed-language notes).
3. File format of PlanSwift jobs and whether export preserves geometry.
4. How the licence treats project data used by the AI features (the reverse-engineering clause is noted in §1).

A trial needs an account and a software install; **not done.** The Acceptable Use Policy bars using the services to develop a competing product, so no trial is opened for FDG's takeoff work without the owner's written consent or a legal opinion (R8).

## 8. Sources (captured 2026-12-16, paraphrased)

https://www.planswift.com/ · `/pricing/` · `/features/` · `/features/auto-takeoff/` · `/features/auto-scale/` · `/features/auto-count/` · `/features/auto-bookmark/` · `/estimating/` · `/about/` · `/compare/planswift-vs-bluebeam/` · `/page-sitemap.xml` · `/ps-plugin-sitemap.xml`

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS]] → [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|QTO master index]] → this document

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
