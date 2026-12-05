# Grand Summit — Engineering Operational Readiness Checklist (WS-09)

Engineering must be able to operate and maintain the property safely from the first hour of each package. Status lives in the [Master Readiness Register](../02_Baseline-and-Gaps/Master_Readiness_Register.csv) (GS-WS09-ENG-001..008, GS-WS10-HRT-003). This checklist is the review aid for condition C2/C4 at the Package Release Review.

| # | Element | Evidence | MRR |
|---|---|---|---|
| 1 | Engineering organization, duty roster and 24/7 on-call | Approved roster covering every shift of the package | ENG-001 |
| 2 | Asset register for all package-critical equipment, numbered to the operations convention | Register reconciled to approved equipment schedules (IG-009, IG-032) | ENG-002 |
| 3 | Equipment tagged; criticality classified | Tag audit; criticality list | ENG-003 |
| 4 | PM plans for critical equipment loaded | PM schedule per asset, from OEM manuals | ENG-004 |
| 5 | Corrective maintenance workflow live (FWIS concerns → FMIS work orders) | Test work order raised and closed | ENG-002 |
| 6 | O&M manuals, as-built drawings, warranties, commissioning records on file | Document turnover register | ENG-005, CON-008 |
| 7 | Critical spares, consumables, tools and calibrated instruments in store | Stock list vs required; calibration certificates | ENG-006 |
| 8 | Vendor support and maintenance contracts with response times | Signed contracts / service agreements | ENG-007 |
| 9 | Operating, shutdown/isolation and emergency procedures for critical plant | Approved procedures at plant rooms | ENG-008 |
| 10 | Competency on priority systems demonstrated in practice | Assessment records (not attendance) | HRT-003 |
| 11 | Maintenance access to all package equipment is safe | Access inspection | CON-005 |
| 12 | BMS alarms routed to a staffed point | Alarm test record (IST-BM-01) | ITB-005 |

**Priority competency topics:** chiller plant · cooling towers and pumps · generators and electrical distribution · boilers/calorifiers and hot water · domestic water and treatment · fire protection · elevators · BMS · STP · other critical equipment (rows TR-ENG-01..10 in the [Manpower and Training Matrix](../06_Hotel-Operations/Manpower_and_Training_Matrix.csv)).

**Note on item 5 (2026-12-05):** on FMIS main, a work order or PM can still be closed with no actor recorded (Issue #11 I11-F02). PR #18 is an unmerged draft, and the approval matrix FBPOIS-ROLE-0004 is Draft. Until FMIS closure authority is approved, a "test work order raised and closed" cannot count as evidence for this item.

## Crosswalk to FEIS-MNT-0002 — Proposal (2026-12-05)

[[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0002 - Asset Maintenance Readiness and Project Handover Standard|FEIS-MNT-0002]] is FDG's project-to-maintenance handover gate (status: Proposed Engineering Standard). The two tables below show where this checklist and the POR registers would feed it. They are **a proposal**: they add no criteria and become binding only when FEIS accepts MNT-0002 and management decides MD-011 and MD-013.

**MNT-0002 §7 Turnover Completeness Matrix → where POR holds the evidence**

| MNT-0002 column | POR source |
|---|---|
| Asset, Criticality | Item 2–3 (ENG-002, ENG-003); asset level needs IG-009 and IG-032 (the MEPF System Register is system level) |
| Asset Master | Item 2 asset register |
| PM Strategy, Job Plans | Item 4 (ENG-004) |
| Spares | Item 7 (ENG-006) |
| Manuals, As-Builts, Warranty | Item 6 (ENG-005, CON-008); Document Submission Checklist |
| LOTO | Item 9 isolation procedures (ENG-008) |
| Training | Item 10 (HRT-003) |
| Baseline | MEPF Commissioning Register test records and setpoints |
| Compliance | Regulatory Compliance Register |
| FMIS Loaded | Operational Handover Register (receiving side not yet available; see POR-0000 §5) |
| Open Items | Punchlist Log; Post-Opening Deficiency Register |
| Readiness, Owner, Approver | MRR status, responsible party and approver for the items above |

**Punch categories (GS-POM-005-A, proposal under MD-013) → MNT-0002 §9 classes**

| POR category | MNT-0002 §9 class |
|---|---|
| A – Safety/Critical | Critical Blocker; also Maintenance Blocker where it prevents safe maintenance |
| B – Functional | Maintenance Blocker or Operational Limitation, depending on impact |
| C – Cosmetic/Finishing | Cosmetic / Non-Maintenance |
| A missing document from the Document Submission Checklist | Documentation Gap |
| B/C item deferred under MD-009 (none possible until MD-009 is decided) | Deferred Approved Item |
