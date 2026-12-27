# FEIS Maintenance & Reliability Intelligence — Master Index

**Branch:** FEIS Maintenance & Reliability Intelligence  
**Status:** Proposed Architecture Extension / Future Capability  
**Owner:** FDG Ecosystem  
**Established:** 2026-10-09

## Purpose

This branch deepens the existing FEIP maintenance standard into a reusable engineering capability for maintenance work management, planning, scheduling, asset maintenance readiness, backlog intelligence, reliability feedback, job-plan learning, and project-to-operations handover.

It does **not** replace:

- [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-003_ASSET_INTELLIGENCE_MODULE_STANDARD|FEIP Asset Intelligence]]
- [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-004_MAINTENANCE_INTELLIGENCE_MODULE_STANDARD|FEIP Maintenance Intelligence]]
- [[08_FEIS_Engineering_Intelligence_Systems/FEIP-STD-010_ENGINEERING_INVENTORY_AND_SPARE_PARTS_INTELLIGENCE_MODULE_STANDARD|FEIP Inventory & Spare Parts Intelligence]]
- [[07_Nex_Core_Intelligence/NEX_CORE_FAILURE_MODE_AND_RELIABILITY_INTELLIGENCE_STANDARD|Nex Failure Mode & Reliability Intelligence]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/00_FMIS_Master_Index|FBPOIS / FMIS]]

FEIS owns engineering methods, job-plan logic, maintainability/readiness criteria, reliability semantics, and engineering acceptance. FBPOIS/FMIS owns facility maintenance execution records, operating backlog, plant/equipment maintenance status, assignments, and maintenance history.

## Canonical Documents

- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0000 - Maintenance and Reliability Intelligence Architecture|FEIS-MNT-0000 — Maintenance & Reliability Intelligence Architecture]]
- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-RSCH-0001 - Maintenance Ready Benchmark and Evidence Register|FEIS-MNT-RSCH-0001 — Maintenance Ready Benchmark & Evidence Register]]
- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0001 - Maintenance Work Readiness Planning and Scheduling Standard|FEIS-MNT-0001 — Maintenance Work Readiness, Planning & Scheduling Standard]]
- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0002 - Asset Maintenance Readiness and Project Handover Standard|FEIS-MNT-0002 — Asset Maintenance Readiness & Project Handover Standard]]
- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0003 - Maintenance Readiness Data Model KPI and Acceptance Tests|FEIS-MNT-0003 — Data Model, KPI & Acceptance Tests]]

## Three Meanings of "Maintenance Ready"

The phrase must not remain ambiguous inside FDG.

### 1. Work Ready
A maintenance job/work order is sufficiently planned and constrained to enter a committed schedule.

### 2. Asset Maintenance Ready
A new, modified, or transferred asset has the master data, maintenance strategy, parts, documents, baselines, responsibilities, and support information needed for sustained operation.

### 3. Maintenance Program Ready
The organization has the roles, processes, backlog controls, systems, data, resources, governance, and feedback loops required to manage maintenance effectively.

These are related but separate readiness states.

## Cross-System Links

- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/02_FMIS/00_FMIS_Master_Index|FMIS]]
- [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0100 - Bidding to Turnover Template Catalog|Construction Turnover]]
- [[14_FDG_Service_Intelligence_System/02_Service_Portfolio/Operations_and_Maintenance_Services/FSvIS-OM-0001 - Maintenance Evidence and Monthly Engineering Reporting Service|Maintenance Evidence & Monthly Reporting Service]]
- [[19_FWAIS — FDG Workflow Automation Intelligence System/FWAIS_Wiki_Index|FWAIS]]
- [[10_FDG_CORE_Intelligence/FDG-CORE-STD-008_EVIDENCE_AND_PROVENANCE_ENGINE_STANDARD|FDG CORE Evidence & Provenance]]
- [[10_FDG_CORE_Intelligence/FDG-CORE-STD-013_MACHINE_LEARNING_AND_PREDICTIVE_INTELLIGENCE_STANDARD|FDG Predictive Intelligence]]
- [[22_FDG_Audit_Intelligence_System/17_Corrective_and_Preventive_Actions/FAIS-CAPA-1700 - Corrective and Preventive Action|FAIS CAPA]]
- [[13_FDG_Legal_Intelligence_System/15_Regulatory_Compliance_Intelligence_Module/FLIS-RCIM-1500 - FDG Regulatory Compliance Intelligence Module|FRCIM]]

## Non-Depletion Rule

This branch is additive. Existing PM evidence, Fire Pump workflows, FMIS records, work-order states, reliability metrics, procurement logic, and prior maintenance standards remain valid unless a future controlled evolution explicitly supersedes them.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS Master Index]] → this document

- [[08_FEIS_Engineering_Intelligence_Systems/06_Maintenance_and_Reliability_Intelligence/FEIS-MNT-0004 - Maintenance Program Readiness and Maturity Assessment Standard|FEIS-MNT-0004 — Maintenance Program Readiness & Maturity Assessment Standard]] — explainable organization/site-level assessment across governance, asset data, strategy, work management, planning/scheduling, materials, workforce, execution, reliability, systems, project handover and continuous improvement. Critical blockers remain visible independently of any aggregate score.

## FPJIS Linked Fire Pump Requirements Pilot — 2026-10-15

[[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/18_FPM-REQ-001_Fire_Pump_Inspection_Evidence_Completeness_Pilot|FPM-REQ-001 Fire Pump Pilot]] is an illustrative record showing how business, functional, software and verification requirements link to one FPJIS source. [[20_FPJIS_FDG_Project_Intelligence_System/35_Core_Completion_and_Roadmap/17_Requirements_View_Compilation_and_Agent_Acceptance_Standard|Linked Requirements Views Standard]] governs the view discipline. FEIS retains engineering method, manufacturer/rule authority and fire-pump technical acceptance criteria; these are **not** established by the example. FBPOIS/FMIS retains field maintenance execution records. No implementation or test has been certified.

## Public-information product benchmarks — 2026-12-14

- Field maintenance benchmark (evidence capture, approval flow, progress curves): [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_PRODUCT_SCOPE_SECURITY_AND_ARCHITECTURE_ADDENDUM_2026-12-14|KANNA addendum]]

Research evidence only; not FDG standards and not build authorization.
