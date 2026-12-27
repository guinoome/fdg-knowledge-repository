---
document_id: FBIS-CASE-RE-0001
title: Post-FBPOIS Reuse Map from BuildWell and DizLog
status: Research synthesis; RECOMMENDATION ONLY; REQUIRES FOUNDER DECISION; not build authorization
classification: Cross-product synthesis of external benchmarks
owner: FBIS Business Intelligence (case studies); decisions reserved to the FDG Founder
created: 2026-12-14
inputs: FBIS-CASE-BUILDWELL-001, FBIS-CASE-DIZLOG-002 (extends FBIS-CASE-DIZLOG-001)
change_policy: Additive only; this file records patterns and does not set FDG priorities
---

# FBIS-CASE-RE-0001 — Post-FBPOIS Reuse Map from BuildWell and DizLog

> **Plain-language summary.** Two products were studied from public information: **BuildWell** (a phone-first estimate-and-invoice app for contractors) and **DizLog** (a modular cloud ERP for the Philippines). This page says, in one place, *which lessons are common to both*, *which FDG asset already covers each one*, and *which later FDG project each lesson would feed*. It is a map for planning, not a plan. Priorities and any build start remain the founder's decision.

Details and evidence labels are in [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-BUILDWELL-001 - BuildWell Contractor Estimating and Invoicing Public-Information Analysis|FBIS-CASE-BUILDWELL-001]] and [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-002 - DizLog Cloud ERP Public-Information Analysis|FBIS-CASE-DIZLOG-002]]; the earlier high-level lesson is [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-001 - DizLog Business Platform Reference|FBIS-CASE-DIZLOG-001]]. Where this page and a dossier differ, the dossier governs.

## 1. Seven patterns both products share

| # | Pattern | BuildWell | DizLog | Why it matters to FDG |
|---|---|---|---|---|
| 1 | **Capture an event once; derive everything else** | estimate → invoice → payment keeps lines | sale/bill/stock move → posting rules → ledger | Removes re-keying, the main source of error in small-business and plant records |
| 2 | **Do not let the AI own the numbers** | AI picks work; stores and BLS wages set prices; send is blocked until flagged prices are confirmed | AI Alerts and Polaris read the books; draft-only API orders | Matches FDG's "evidence over assumption" and "AI is a tool, not the authority" |
| 3 | **Drafts, not surprises** | AI output and sent documents are gated by the owner | API-created orders are drafts that move no stock or money | Safe default for any agent or integration touching records |
| 4 | **Immutable once issued; revise, don't edit** | revision retires the old link; new signature | approval hierarchies, baselines with revision history | Audit trail requirement shared with FAIS and FPJIS |
| 5 | **Link, not login, for outsiders** | client portal by signed expiring link | supplier portal for POs, invoices, price proposals | Low-friction external parties without account sprawl |
| 6 | **Modular entitlements** | one plan, all features | tier picks N modules; metered locations, registers, warehouses, users | Template for [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] subscription design |
| 7 | **Local compliance as a packaged layer** | US sales tax and permit fee as user-set lines | BIR, mall files, SSS/PhilHealth/Pag-IBIG, SC/PWD discounts | Philippine compliance must be a replaceable pack, not scattered code |

## 2. Which later FDG project each lesson would feed (candidates; **not a sequence**)

| Candidate project area | Lessons that apply | Existing FDG anchor | Notes |
|---|---|---|---|
| **Contractor estimate-to-invoice and project cost** | BuildWell 1–5 and the joined BOQ→job→PO→labour→ledger record from DizLog | [[Projects/Active/FDG QTO BOQ Estimate Toolkit/README|QTO BOQ toolkit]], [[Projects/Active/FDG Construction Lifecycle Workspace/README|Lifecycle Workspace]], [[Projects/Active/FDG Construction Management Professional Toolkit/README|Management Pro]], [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0000 - FDG Engineering QTO Architecture|FEIS-QTO-0000]] | Most overlap with work that already exists. Several toolkits carry documented open focused-test failures (see their status files), so repair precedes extension. |
| **Hospitality and POS operations** | DizLog POS compliance pack, PMS-or-connect duality, folio charges, housekeeping-to-stock | [[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|FPJIS-HOSP package]], [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-ODOO-OGIS-001 - Odoo OGIS Hospitality Reference|Odoo OGIS]] | Blueprint package is complete and **not build-authorized**. |
| **Common Business Core and payroll** | DizLog posting rules, masters, approvals, payroll output checklist | [[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 - FDG Common Business Core Architecture|FBIS-ARCH-CBC-001]], [[11_FDG_Business_Intelligence_System/16_Strategic_Roadmap/FBIS-ROADMAP-CBC-001 - Common Business Core Development Sequence|FBIS-ROADMAP-CBC-001]], [[11_FDG_Business_Intelligence_System/08_Business_Operating_System/FBIS-OPS-PAYROLL-001 - FDG Payroll Portable Edition|FBIS-OPS-PAYROLL-001]] | Foundation for the other two; ask whether the core precedes verticals. |
| **FDG Business Platform (commercial layer)** | Module entitlements, metered units, trial-first, transparent pricing, API safety pattern | [[Projects/Active/FDG Business Platform/README|FDG Business Platform]], [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-IDEA-0001 - FDG Business Platform|FPJIS-IDEA-0001]] | Subscription and consumer-trust review required before any trial or auto-renewal design. |

## 3. Cross-cutting gates before any of the above starts

Each already exists in FDG; none is waived by this page.

1. **Source-to-build and architecture-narrow gates** — [[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|Architecture Complete, Build Narrow and Exist First, Enhance by Traceable Patches]] (cited there).
2. **Security** — [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0805 - JWT Session Revocation and Account Deletion Gate|FSIS-0805]].
3. **Legal and consumer trust** — [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] (auto-renewing trials, AI data sharing, privacy), [[13_FDG_Legal_Intelligence_System/09_Procurement_and_Commercial_Law/FLIS-0900 - Procurement and Commercial Law|FLIS-0900]].
4. **Philippine payments** — provider-replaceable interface per the [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS_PayMongo_Phase_1_Case|PayMongo Phase 1 case]]; US-only rails seen in BuildWell (Stripe ACH) do not transfer.
5. **Prior FBPOIS work first** — FBPOIS remains the active product line ([[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]]); nothing here displaces its open gates.

## 4. Decisions reserved to the Founder (**REQUIRES HUMAN APPROVAL**)

1. Which candidate area, if any, follows FBPOIS, and in what order.
2. Whether to spend an account/trial or specialist demo on DizLog to answer the open questions in its dossier (creating accounts, adding a payment card, or booking a demo are not done). BuildWell's terms, in force since 2026-12-25, bar using its services to build a competing product, so a BuildWell trial needs its written consent or a legal opinion first.
3. Whether Philippine price and wage data sources for a BuildWell-style estimate can be identified and licensed (sources are **[unknown]** and must be verified; none are assumed here).

## 5. Public-information method used (reusable)

For future benchmarks of this kind: (1) read only public pages, sitemap, privacy policy, store listings and public API docs; (2) record evidence labels **observed / inferred / unknown** on every claim; (3) capture dates and limits; (4) paraphrase, never reproduce text, screenshots or catalogs; (5) map every pattern to an existing FDG asset before proposing anything new (REUSE → EXTEND → MERGE → REPLACE → NEW); (6) list open questions and the approval needed to answer them; (7) never create accounts, add payment methods, scrape, or intercept traffic without explicit founder approval. Precedents: [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008]], [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA study]], [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/FPJIS-FUTURE-0006 - Sharkware BYD Shark 6 Infotainment Benchmark and Public-Site Analysis|FPJIS-FUTURE-0006]].

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[11_FDG_Business_Intelligence_System/13_Case_Studies/13_Case_Studies_Master_Index|13 Case Studies Master Index]] → this document

## Takeoff and markup platform benchmarks — 2026-12-16

- Engineering takeoff and drawing-review benchmarks (FEIS): [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|PlanSwift]] · [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|Bluebeam]] · [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0004 - Takeoff and Markup Platform Build Effort and Token Estimate|build and token estimate]]

Research evidence only; not FDG standards and not build authorization.

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- Rule (1) of the benchmark method above also covers each site's terms of use: read them before any automated fetch, and record the check. Founder approval under rule (7) does not make scraping or traffic interception lawful where those terms or the law forbid it; read by hand or skip instead (R1, R8).

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
