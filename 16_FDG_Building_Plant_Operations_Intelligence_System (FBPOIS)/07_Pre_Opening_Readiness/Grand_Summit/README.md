# Grand Summit Hotel — Pre-Opening Readiness Package (Rev 1)

FBPOIS POR instance · standard [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0001 - Readiness Register Data Standard|FBPOIS-POR-0001]] · prepared 2026-11-30 · **planning baseline, not an approved construction or opening schedule**

## Read first

0. [**GS-POM-001 Rev 1 — Pre-Opening Master Plan**](00_Project-Control/GS-POM-001_Rev1_Pre-Opening_Master_Plan.md) — the plan itself: executive summary, phased release, responsibilities, workstream plans, timeline, controls, decisions.
1. [Baseline Summary and management questions](02_Baseline-and-Gaps/Baseline_Summary.md) — what is known, assumed, unknown, and what management must decide.
2. [Management Readiness Dashboard](08_Schedule-and-Reporting/Management_Readiness_Dashboard.md) — computed from the registers.
3. [Contractor Pre-Punchlist Procedure](03_Construction-and-Turnover/Pre-Punchlist/Pre_Punchlist_Procedure.md) — what Construction must self-inspect and submit before asking for the initial punchlist.
4. [Information Request List](01_Source-Documents/Information_Request_List.csv) — the 53 documents to collect, Critical first.
5. [**Management Decision Brief — MD-013 and IG-035**](00_Project-Control/Management_Decision_Brief_MD-013_IG-035.md) — the two items management must sign before the pre-punchlist kit is issued: entry criteria and punch categories, and the heat pump records request.

## Contents

| Folder | Controlled documents (GS-POM IDs per brief §10) |
|---|---|
| `00_Project-Control/` | **GS-POM-001 Rev 1 Master Plan** · GS-POM-001 brief Rev 0 (original, unmodified) · GS-POM-015 Management Decision Log · Management Decision Brief MD-013 / IG-035 · Change History |
| `01_Source-Documents/` | GS-POM-013 Source Document Inventory · Source Audit Summary · Information Request List |
| `02_Baseline-and-Gaps/` | GS-POM-002 **Master Readiness Register (authoritative status)** · GS-POM-014 Information Gap Register · Baseline Summary |
| `03_Construction-and-Turnover/` | GS-POM-005 Construction & Turnover Register (template — needs area list, IG-002) · **`Pre-Punchlist/` GS-POM-005-A contractor self-inspection kit**: procedure, 203-check library by area type (incl. heat pump room), certificate, RFPI form, document checklist, self-inspection / RFPI / punchlist logs, printable Excel kit |
| `04_Engineering-and-Commissioning/` | Utility Readiness Register · MEPF System Register · GS-POM-004 MEPF Commissioning Register (integrated tests) · Technical Review & Integrated Testing Plan · Engineering Operational Readiness Checklist |
| `05_Guestrooms-and-Facilities/` | GS-POM-006 Guestroom Acceptance Register (template — needs room list, IG-002/003) · acceptance checklist · Room Inventory request + template (REQ-004): `por_tool.py rooms` checks the list and drafts register rows |
| `06_Hotel-Operations/` | GS-POM-007 Departmental Readiness Register · GS-POM-009 Manpower & Training Matrix · Operational Trial Plan |
| `07_Compliance-and-Risk/` | GS-POM-008 Regulatory Compliance Register · GS-POM-010 Master Risk & Issue Register · Fire/Life Safety & Security Checklist |
| `08_Schedule-and-Reporting/` | GS-POM-003 Integrated Master Timeline (50 linked activities, indicative windows, no critical path yet) · GS-POM-012 Dashboard (Markdown + Excel workbook) · Weekly report template |
| `09_Phased-Opening-and-Handover/` | GS-POM-011 Phased Opening Release Register · GS-POM-016 Operational Handover Register (template) · Post-Opening Deficiency Register (template) · Opening Authorization Checklist · Final Operational Handover Checklist |
| `10_QA-and-Handover/` | QA Report (generated) · Handover |

## Update workflow

1. Receive a document → add a `SRC-xxx` row in the Source Inventory (exact file name, revision, status, authority). Do not modify the original.
2. Update the affected gap (`Received` → `Under Review` → `Resolved` with evidence and authority) and the linked MRR items. Never overwrite a value silently: if it conflicts with an earlier record, keep both, log the conflict in the gap register and wait for the responsible authority.
3. Record the change in `00_Project-Control/Change_History.md` (what, why, who authorized).
4. Regenerate and check (from the repository root):

```bash
P="16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/Grand_Summit"
python3 tools/pre-opening-readiness/por_tool.py validate  "$P" --report "$P/10_QA-and-Handover/QA_Report.md"
python3 tools/pre-opening-readiness/por_tool.py dashboard "$P" --out "$P/08_Schedule-and-Reporting/Management_Readiness_Dashboard.md"
python3 tools/pre-opening-readiness/por_tool.py workbook  "$P" "$P/08_Schedule-and-Reporting/Grand_Summit_Readiness_Workbook.xlsx"
python3 tools/pre-opening-readiness/por_tool.py app       "$P" "$P/03_Construction-and-Turnover/Pre-Punchlist/App/Grand_Summit_Pre_Punchlist_App.html"
python3 tools/pre-opening-readiness/por_tool.py kit       "$P" "$P/03_Construction-and-Turnover/Pre-Punchlist/Grand_Summit_Pre_Punchlist_Kit.xlsx"
# when the room inventory arrives (kept outside the repository until MD-012 is decided):
python3 tools/pre-opening-readiness/por_tool.py rooms     "$P" <inventory.xlsx> --rows <folder>
python3 tools/pre-opening-readiness/por_tool.py app       "$P" <app.html> --rooms <inventory.xlsx>
```

The workbook is a convenience copy with dropdowns and live formulas. **Edit the CSVs, not the workbook**; regenerate the workbook after each change. A register that fails validation is not reported and the workbook is not rebuilt.

## Rules carried from the brief

No invented room counts, floor groupings, capacities, dates, owners, approvals or test results. No item is Accepted without a reviewed record, verifier, approver and date. Reported concerns stay "reported" until verified. Dashboards do not authorize opening; only the designated management authority can release a package, and never over a mandatory statutory or life-safety requirement.
