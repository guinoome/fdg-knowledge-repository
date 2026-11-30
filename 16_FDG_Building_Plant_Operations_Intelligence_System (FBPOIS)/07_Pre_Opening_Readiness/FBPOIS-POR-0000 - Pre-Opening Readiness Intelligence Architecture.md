---
document_id: FBPOIS-POR-0000
title: Pre-Opening Readiness Intelligence (POR) — Architecture and Boundaries
status: FOUNDER_DIRECTED_BASELINE / MANAGEMENT_REVIEW_OPEN
owner: FBPOIS
contributors: FEIS, FLIS (FRCIM), FPJIS, FMIS, FWIS
created: 2026-11-30
source_reference: GS-POM-001 Rev 0 (Grand Summit brief, 2026-11-30); founder instruction 2026-11-30
first_instance: Grand Summit Hotel (07_Pre_Opening_Readiness/Grand_Summit)
---

# FBPOIS-POR-0000 — Pre-Opening Readiness Intelligence

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)_Master_Index|FBPOIS]] → [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/07_Pre_Opening_Readiness_Master_Index|07 Pre-Opening Readiness]] → this document

## 1. Decision

Founder direction (2026-11-30): pre-opening planning is a **new FBPOIS branch, separate from FWIS and FMIS**.

POR covers the period **before** a facility (or a phase of it) is released to operations: construction completion, utilities, MEPF testing and commissioning, life safety, statutory approval, room/area acceptance, departmental readiness, staffing, procurement, trials and the formal release decision.

Governing principle (from GS-POM-001 §1.1, adopted for every POR instance):

> A facility is not ready because the schedule says it should be. It is ready because the work has been completed, verified, documented, accepted and authorized.

## 2. Why a separate branch

| | POR (pre-opening) | FWIS (daily operations) | FMIS (maintenance) |
|---|---|---|---|
| Lifecycle | Construction → acceptance → release | Live operations | Live asset care |
| Core record | Readiness item with evidence and acceptance | Concern, shift, room engineering status, OOO/OOS | Asset, PM plan, work order |
| Authority | Project delivery + management release | Engineering operations | Engineering maintenance |
| Ends when | Package released and handed over | — | — |

Putting pre-opening items into FWIS concerns or FMIS work orders would mix "not yet accepted" construction scope with live operating records and break the authority boundaries already set in [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04_User_Roles/FBPOIS-ROLE-0004 - Workflow Authorization Matrix|FBPOIS-ROLE-0004]].

## 3. What POR owns

1. **Readiness registers** — one authoritative status per requirement ([[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0001 - Readiness Register Data Standard|FBPOIS-POR-0001]]).
2. **Evidence discipline** — every statement is classed (verified fact, reported, assumption, proposal, open question, ...). Nothing becomes a fact or "Accepted" without a reviewed record.
3. **Baseline-first sequence** — Source Inventory → Information Gaps → Readiness Register → technical review → schedule → dashboard. The schedule and dashboard are not presented as authoritative until the baseline is reviewed.
4. **Phased release gates** — each package must satisfy five conditions: safety/statutory, technical, construction/facility acceptance, operational, management authorization. A critical life-safety or statutory deficiency is a no-go; no internal waiver overrides a mandatory statutory requirement.
5. **Operational handover** — the controlled transfer into FWIS/FMIS (§5).

## 4. What POR consumes (does not duplicate)

| Need | Canonical owner |
|---|---|
| Philippine permit/obligation catalogue (sanitary, water, STP discharge, PCO, hazardous waste) | [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1504 - Philippine Permit and Obligation Catalog|FRCIM catalogue]] — candidate references only; applicability is confirmed by project Compliance |
| Commissioning / return-to-service semantics | [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/00_Maintenance_and_Reliability_Intelligence_Master_Index|FEIS Maintenance & Reliability]] |
| Property / building / floor / room hierarchy and naming | [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/03_Sharing_Data_Platform/FBPOIS-SDP-0003 - Organization & Property Hierarchy|FBPOIS-SDP-0003]], [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/03_Sharing_Data_Platform/FBPOIS-SDP-0004 - Data Governance Standards|SDP-0004]] |
| Project execution and acceptance governance | FPJIS |

Engineering criteria (capacities, temperatures, pressures, flows, test tolerances, statutory requirements) are **never** set by POR. They come from approved design documents, specifications, standards, authorities and competent engineering review, cited with revision.

## 5. Handover into operations (POR → FWIS / FMIS)

At each package release, accepted items transfer once, with their evidence:

| POR record | Becomes | In |
|---|---|---|
| Accepted MEPF system/asset + O&M, warranty, as-built refs | Asset record + PM plan seed | [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/04_FMIS_Plant_and_Equipment_Model|FMIS plant & equipment]] |
| Accepted room / area + release decision | Room engineering status = available | [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/01_FWIS/FWIS-SPEC-0009 - Room Engineering Status|FWIS-SPEC-0009]] |
| Residual defect accepted under an approved process | Post-opening deficiency → FWIS concern / FMIS corrective work order | FWIS-SPEC-0007 / FMIS-06 |
| Package-specific operating restriction | OOO/OOS or restriction record | FWIS-SPEC-0008 |

The Operational Handover Register (per instance) records each transfer, the receiving party and any open condition. Asset numbering should follow the operations convention so nothing is re-tagged (gap item in the Grand Summit instance: IG-032).

## 6. Reuse

POR is written once and instantiated per property or project. An instance is a folder of CSV registers plus Markdown control documents, validated by `tools/pre-opening-readiness/por_tool.py`. The Grand Summit Hotel is the first instance.

Implementation choice (2026-11-30): **CSV registers are canonical** (diffable in Git, open in Excel, offline, provider-neutral); the Excel workbook and Markdown dashboard are generated from them so dashboard figures can never be typed in by hand. A future FBPOIS application may load the same CSV schema; that is a separate, unauthorized work package.

## 7. Status

Architecture and first instance created 2026-11-30 from GS-POM-001 Rev 0. No project records other than the brief have been supplied, so every project fact in the instance is reported information, assumption or open question. Management review of definitions (Grand Summit MD-011) and record confidentiality (MD-012) remain open.
