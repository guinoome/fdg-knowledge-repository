# 16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS) Master Index

## Sub-Directories
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/00_Architecture_Master_Index|00_Architecture]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/01_FWIS/01_FWIS_Master_Index|01_FWIS]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/00_FMIS_Master_Index|02_FMIS]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/03_Sharing_Data_Platform/03_Sharing_Data_Platform_Master_Index|03_Sharing_Data_Platform]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04_User_Roles/04_User_Roles_Master_Index|04_User_Roles]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04A_Workflow_Engine/04A_Workflow_Engine_Master_Index|04A_Workflow_Engine]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/05_API/05_API_Master_Index|05_API]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/00_Master_Index|06_Incremental Release & Patch Governance]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/07_Pre_Opening_Readiness_Master_Index|07_Pre-Opening Readiness (POR)]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → this document

## Direct Child Documents

- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/implementation/README|README]]

## Business platform implementation relationship

- [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] — client-facing ecosystem hub and module portfolio experience.
- [[Projects/Active/FDG Business Platform/docs/UNIFIED_ACCOUNT_MODULAR_ARCHITECTURE|Unified Account and Modular Subscription Architecture]] — separates account navigation from module, branch, permissions, billing, and operational scopes.
- [[Projects/Active/FDG Business Platform/fuel-station/README|Fuel Operations]] — first connected, domain-native operational module; implementation evidence does not replace FBPOIS knowledge authority.


---

## Cross-System Regulatory Compliance Module — 2026-10-03

FBPOIS consumes the canonical [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1500 - FDG Regulatory Compliance Intelligence Module|FDG Regulatory Compliance Intelligence Module (FRCIM)]] for facility environmental and operating compliance.

Primary FBPOIS uses include permit passports, PTO/WDP condition monitoring, PCO records, SMR/CMR evidence, hazardous-waste chain-of-custody, chemical inventory, sanitary compliance, recurring inspections, reporting and renewals.

- [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1503 - Permit Obligation Lifecycle and Workflow|Permit Obligation Lifecycle and Workflow]]
- [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1504 - Philippine Permit and Obligation Catalog|Philippine Permit and Obligation Catalog]]
- [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1506 - Compliance Calendar Alerts and Regulatory Change Standard|Compliance Calendar and Regulatory Change]]
- [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1505 - Cross-System Integration Contract|Cross-System Integration Contract]]

Boundary: FBPOIS remains the operating-record authority for facility/asset data and monitoring evidence. It references FRCIM obligations instead of duplicating regulatory rules.

## Hospitality Operations Interface — 2026-10-07

The future FDG Hospitality Operations Platform consumes FBPOIS/FWIS as the authoritative source for engineering concerns, room engineering status, OOO/OOS, maintenance work, plant operations and technical evidence:

[[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/06_Housekeeping_Guest_Request_and_Engineering_Blueprint|Hospitality Housekeeping / Guest Request / Engineering Blueprint]]

[[20_FPJIS_FDG_Project_Intelligence_System/34_Hospitality_Operations_and_Hotel_Management_Blueprints/00_Master_Index|Hospitality Blueprint Package]]

Hospitality may display room engineering state and guest impact, but it must not create a duplicate maintenance authority or independently clear FBPOIS engineering restrictions.

---

## Maintenance Readiness Relationship — 2026-10-09

FBPOIS/FMIS consumes the engineering semantics defined by:

[[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/00_Maintenance_and_Reliability_Intelligence_Master_Index|FEIS Maintenance & Reliability Intelligence]].

Operational implementation remains in [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/00_FMIS_Master_Index|FMIS]].

The relationship adds:
- work-readiness assessment;
- Planning Backlog / Ready Backlog;
- structured constraints;
- JobPlan / WorkPackage linkage;
- maintenance kitting/reservation state;
- capacity-aware schedule commitments;
- break-in work;
- post-maintenance testing / return-to-service;
- asset maintenance-readiness handover.

It does not merge FEIS and FBPOIS or transfer facility maintenance-record ownership to FEIS.


## First Reusable Productized Slice — 2026-10-12

The first narrow FBPOIS baseline is:

[[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-L1A-0001 - Concern-to-Clearance First Working Baseline|FDG Engineering Operations — Concern-to-Clearance]]

Target first baseline: `FBPOIS-L1A-R0.1.0`.

This does **not** mean finishing all of FBPOIS. It composes the minimum reusable chain from existing FWIS/FMIS knowledge and implementation, freezes a working local baseline, then evolves through [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-PATCH-0000 - Patch Register|traceable patches]].

External workflow UX benchmark: [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA Competitive Workflow and Field UX Study]]. This is a research reference only; it does not alter FBPOIS/FMIS authority or authorize a new interface.


## Engineering Evidence-to-Clearance — Founder Product Direction, 2026-11-08

**Next FBPOIS product:** [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FDG Engineering Evidence-to-Clearance]].

The existing [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-L1A-0001 - Concern-to-Clearance First Working Baseline|Concern-to-Clearance L1A baseline]] remains the first bounded workflow inside this product. E2C composes FMIS maintenance records, FWIS operational/restriction records and the shared workflow engine. Do not create a separate maintenance-reporting application.

For reusable field-workflow and reporting UX patterns, consult the [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA competitive study]]. KANNA is a benchmark only, not a dependency or source of FDG engineering authority.

**Status:** product direction and canonical references recorded on main; site approval matrix, actor-bound implementation, tests and facility acceptance remain open under Issue #11.


## Pre-Opening Readiness (POR) — founder direction, 2026-11-30

New FBPOIS branch, **separate from FWIS and FMIS**: [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/07_Pre_Opening_Readiness_Master_Index|07 Pre-Opening Readiness]]. Covers construction completion, utilities, MEPF commissioning, life safety, statutory approval, room/area acceptance, departmental readiness and phased release; hands accepted scope to FMIS (assets) and FWIS (room status, restrictions, residual defects) at each release ([[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0000 - Pre-Opening Readiness Intelligence Architecture|FBPOIS-POR-0000]]).

First instance: Grand Summit Hotel, Rev 0 baseline (2026-11-30). Registers validated by `tools/pre-opening-readiness/por_tool.py`; no project records beyond the brief have been supplied, so no readiness is claimed.

**2026-12-05:** the Grand Summit package is at Rev 2.9: Rev 1 master plan, pre-punchlist kit and field app, and Google sync verified live on a TEST sheet. It is still awaiting project records and management decisions. POR's remaining items and the receiving-side gaps in FWIS and FMIS are recorded in FBPOIS-GAP-0001 (branch `claude/fbpois-open-items-2026-12-04`).
