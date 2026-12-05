---
document_id: FBPOIS-POR-0001
title: Pre-Opening Readiness — Register Data Standard
status: PROPOSED_STANDARD / MANAGEMENT_APPROVAL_OPEN
owner: FBPOIS
created: 2026-11-30
source_reference: GS-POM-001 Rev 0 §3, §9, §11, §13, §14.3
enforced_by: tools/pre-opening-readiness/por_tool.py (validate)
---

# FBPOIS-POR-0001 — Readiness Register Data Standard

Parent: [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0000 - Pre-Opening Readiness Intelligence Architecture|FBPOIS-POR-0000]]

The values below are the controlled lists. The checker enforces every rule marked ✔; a register that fails is not reported to management and the workbook is not built.

## 1. Register model

- **Master Readiness Register (MRR)** is the only place a requirement's status lives. Specialist registers (utilities, MEPF systems, tests, compliance, departments, manpower, packages) hold detail and link to an MRR item by ID instead of copying its status. ✔ links resolve
- CSV, UTF-8, one header row. Register files and ID patterns are fixed in `por_tool.py: REGISTERS`.
- IDs are stable and never renumbered. Superseded rows are kept with status `Superseded` and `superseded_by`. ✔
- Multi-value references are `;`-separated IDs. ✔ every reference must exist

## 2. Evidence classes (`evidence_class`)

Verified fact · Reported information · Assumption · Proposal · Open question · Not applicable · Verified complete · Accepted

- `Verified fact`, `Verified complete`, `Accepted` require an `evidence_reference` (document ID, revision, page/sheet, or record ID). ✔
- A photograph can show apparent installation or a defect at a time and place; it does not prove design compliance, capacity, performance or acceptance.

## 3. Statuses (`status`)

GS-POM-001 §9.1 list — Not Started · In Progress · Pending Dependency · For Inspection · For Acceptance · Accepted · On Hold · Rejected / Rework · Reported Complete – Evidence Pending · Not Applicable — plus the §14.3 baseline values Pending Verification · Not Provided · To Be Confirmed, and Superseded.

| Rule | Check |
|---|---|
| `For Acceptance`, `Accepted`, `Not Applicable` need an evidence reference (for N/A: the documented rationale) | ✔ |
| `Accepted` also needs verifier, approver, actual completion date, and evidence class Accepted/Verified complete | ✔ |
| `Accepted` never means installed, reported complete or tested | policy |
| Baseline default: `Not Started` when no work is evidenced; `Not Provided` when source information is missing; `To Be Confirmed` for an unresolved fact. Never default to `In Progress`. | policy |

## 4. Workstreams

`WS-01` … `WS-14` as defined in GS-POM-001 §5 (titles copied in Appendix A, so a second instance does not need the Grand Summit brief), plus **`PGM` (Program Governance)** — a documented extension for items that belong to no single workstream: coordinator appointment, release authority, decision log, risk method, package definition. ✔ every WS-01..WS-14 must have at least one item.

## 5. Dates

- ISO `YYYY-MM-DD`. ✔
- Any planned/target/forecast date must carry a `date_basis`: Approved · Forecast · Provisional · Indicative · Actual. `Not Set` with a date is rejected. ✔
- No arbitrary durations. A critical path may be flagged only when duration and calendar exist. ✔

## 6. Risk

Ratings Critical · High · Medium · Low · Unassessed. A rating other than Unassessed is rejected until the project's risk-method item (Grand Summit: `GS-PGM-GOV-005`) is Accepted. ✔ Candidate priorities from a brief are kept in `candidate_priority`, not in the rating.

## 7. Accountability

Each item names Accountable, Responsible, Verifier and Approver (roles until individuals are confirmed). Responsible = Verifier = Approver raises a warning so the overlap is visible and consciously accepted. ✔

## 8. Information gaps

Statuses Open · Requested · Received · Under Review · Resolved. `Resolved` needs the response evidence, the resolution and who resolved it when. A gap is not closed just because a related file exists. ✔

## 9. Package release

Each package has five condition rows (C1 safety/statutory, C2 technical, C3 construction/facility, C4 operational, C5 management authorization). `Satisfied`/`Authorized` need evidence and assessor; `Authorized` also needs authority and date. ✔ Dashboards never authorize release.

## 10. Dashboard metrics

Computed only from the registers (`por_tool.py dashboard` / workbook formulas). Status bands are mutually exclusive: Accepted · Verified awaiting acceptance · Reported/for inspection · In progress · Blocked/rework/on hold · Not started · Unknown. Every percentage states its denominator; Not Applicable and Superseded are excluded only with a recorded rationale; unknown is never counted as done. No single "% ready" figure.

## Appendix A — Workstream titles (added 2026-12-05)

These titles are copied from the GS-POM-001 Rev 0 brief §5 headings (brief lines 241–761), so a second POR instance can read this standard without the Grand Summit brief. The statuses are already listed in §3. An instance may rename a workstream for its own scope only through its decision log. The standard itself stays proposed until it is approved (Grand Summit MD-011).

| Code | Workstream |
|---|---|
| WS-01 | Construction Completion and Project Turnover |
| WS-02 | Permanent Utilities and Infrastructure |
| WS-03 | Mechanical, Electrical, Plumbing, and Fire Protection Systems |
| WS-04 | Testing, Commissioning, and Integrated Systems Validation |
| WS-05 | Fire and Life Safety Readiness |
| WS-06 | Guestrooms, Bathrooms, and Hotel Facilities |
| WS-07 | IT, Telecommunications, and Building Automation |
| WS-08 | Hotel Departmental Operational Readiness |
| WS-09 | Engineering Operations and Maintenance Readiness |
| WS-10 | Manpower, Training, and Competency |
| WS-11 | Statutory and Regulatory Compliance |
| WS-12 | Procurement, Inventory, and Supplier Readiness |
| WS-13 | Safety, Security, and Risk Management |
| WS-14 | Pre-Opening Trials and Operational Validation |
| PGM | Program Governance (POR extension, §4) |
