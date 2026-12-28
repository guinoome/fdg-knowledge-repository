# Grand Summit Hotel — Pre-Opening Master Plan

| Document control | |
|---|---|
| Document ID | GS-POM-001 |
| Revision | **1** — master plan issued from the Rev 0 brief and the validated baseline registers |
| Date | 30 November 2026 |
| Project | Grand Summit Hotel, NUSTAR Resort and Casino |
| Target opening | February 2027 — **provisional**; exact date awaits management (MD-001) |
| Opening strategy | Phased (Packages A, B, C, Final) |
| Governance | Management-led |
| Prepared by | Claude Code for the Master Readiness Coordinator (appointment open) |
| Reviewed by / Approved by | Pending: General Manager / Corporate Management |
| Status | **For management review.** Not an approved construction or opening schedule |
| Supersedes | Rev 0 brief ([GS-POM-001_Rev0_Pre-Opening_Master_Plan_Brief.md](GS-POM-001_Rev0_Pre-Opening_Master_Plan_Brief.md)), which stays on file unchanged as the source specification |
| FBPOIS standard | [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0000 - Pre-Opening Readiness Intelligence Architecture\|POR-0000]] · [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/07_Pre_Opening_Readiness/FBPOIS-POR-0001 - Readiness Register Data Standard\|POR-0001]] |

> **Governing principle.** Grand Summit is not ready because the schedule says so. It is ready when the applicable work has been completed, verified, documented, accepted and authorized.

---

## 1. Executive readiness summary

**Position on 30 November 2026.** The plan, registers and controls are in place. Readiness itself is **unverified**: apart from the brief, no project record has been supplied (no construction schedule, drawings, room list, equipment schedule, test record or permit).

| Indicator (computed from registers) | Now |
|---|---|
| Readiness requirements (14 workstreams + program governance) | 109, of which 0 accepted |
| Opening-blocker candidates | 55 |
| Information gaps open (Critical) | 34 (17) |
| Documents to collect (Critical) | 52 (18) |
| Management decisions pending | 12 |
| Timeline | 50 activities with logic links and indicative windows; critical path not yet calculable |

**What management must do in the next two weeks (by 15 Dec 2026, indicative):**

1. Confirm the exact opening date and the Package A scope: rooms, floors, outlets, and areas still under construction (MD-001 to MD-004).
2. Appoint the Master Readiness Coordinator (MD-006) and confirm who authorizes each release (MD-007).
3. Direct Construction to issue the approved schedule and the **Pre-Operations Readiness Timeline** (utilities, pre-holiday testing, carry-over), and Engineering to issue the approved MEPF design and equipment schedules.
4. Direct Compliance to confirm the statutory approval matrix.

These four actions close the **Baseline Review gate (TL-118)**. Until that gate is passed, dates in this plan are planning windows, not commitments.

**Top exposures (candidates, to be rated under the approved risk method):** permanent utility timing (R-001); fire-protection integration and approvals (R-004, R-010); emergency power testing (R-005); hot-water return arrangement (R-003, R-012); chilled water for initial rooms (R-006); absence of project records (R-011).

---

## 2. Scope

The program covers every facility, system and service needed for the approved opening scope, including dependencies on existing NUSTAR operations. The physical scope comes from approved drawings, the room inventory, schedules and management decisions. None of these has been received yet (IG-002, IG-003, IG-004, IG-017). No facility is assumed to open on day one unless management includes it in a package.

**Out of scope for this plan:** design authority, contractual acceptance between owner and contractor, and statutory interpretation. These stay with the engineer of record, Project Management and the authorities respectively.

---

## 3. Phased opening strategy and release criteria

| Package | Proposed scope (to be confirmed) | Validation |
|---|---|---|
| **A** | Initial guestrooms and essential supporting facilities | Full technical and operational readiness for the initial room inventory |
| **B** | Expanded guestrooms and supporting areas | Added rooms plus every affected shared system re-validated at the higher load |
| **C** | Restaurants, function rooms, amenities | Facility-specific readiness and operational acceptance |
| **Final** | Full hotel operations | Readiness across all operating areas |

**Every package must satisfy all five conditions** (tracked per package in the [Phased Opening Release Register](../09_Phased-Opening-and-Handover/Phased_Opening_Release_Register.csv)):

| | Condition | Principal evidence |
|---|---|---|
| C1 | Safety and statutory compliance | Authority approvals; fire-alarm, suppression, fire-pump and integrated tests; drills |
| C2 | Technical readiness **for the package load** | Utility, MEPF, elevator and IT acceptance, including shared systems |
| C3 | Construction and facility acceptance | Room/area acceptance records; turnover certificates; defect status |
| C4 | Operational readiness | Staffing, competency, SOPs, inventory, trials passed |
| C5 | Management authorization | Signed [Opening Authorization Checklist](../09_Phased-Opening-and-Handover/Opening_Authorization_Checklist.md) |

**No-go rule.** A critical life-safety or statutory deficiency stops a release. Other deficiencies may proceed only through the approved residual-defect process (MD-009), with a documented risk assessment, owner, date and any operating restriction. No internal waiver overrides a mandatory statutory requirement.

**Shared-infrastructure rule.** No area is released only because its own construction is complete. The following must be verified for the intended load: chiller capacity and distribution, domestic water and pressure, hot-water generation and circulation, electrical load and emergency power, elevator availability, fire protection, STP and drainage, housekeeping infrastructure and engineering coverage (GS-WS02-UTL-010).

---

## 4. Governance and decision rights

### 4.1 Responsibility model (proposed; names to be confirmed)

| Workstream | Accountable | Responsible | Verifier | Approver |
|---|---|---|---|---|
| WS-01 Construction & turnover | Project Management / Construction | Contractor / PM | Engineering | GM |
| WS-02 Permanent utilities | Engineering | Construction | Engineering | GM |
| WS-03 MEPF systems | Engineering | Engineering / Contractor | Engineering | GM |
| WS-04 Testing & commissioning | Engineering | Contractor | Engineering | Engineering → GM |
| WS-05 Fire & life safety | Engineering / Security | Contractor / Security | Engineering / Security | Management + authority |
| WS-06 Guestrooms & facilities | Engineering / Rooms | Construction / Engineering | Engineering | Management |
| WS-07 IT, telecom, BMS | IT (BMS: Engineering) | IT / Contractor | IT / Department heads | GM |
| WS-08 Departmental readiness | GM | Department heads | GM | GM |
| WS-09 Engineering O&M | Engineering | Engineering | Engineering | GM |
| WS-10 Manpower & training | HR | HR | Department heads | GM |
| WS-11 Statutory compliance | Compliance | Compliance | Compliance | Management (authority approval is separate) |
| WS-12 Procurement | Procurement | Procurement | Finance | GM |
| WS-13 Safety & security | Security / Safety | Security / Safety | Security / Safety | GM |
| WS-14 Trials | GM | Coordinator | GM | Management |
| PGM Program governance | GM / Corporate | Coordinator | — | Corporate Management |

Item-level assignments are in the [Master Readiness Register](../02_Baseline-and-Gaps/Master_Readiness_Register.csv). The same person is not responsible, verifier and approver by default; the checker flags any such overlap.

### 4.2 Approval boundaries

A contractor's completion report is not Engineering acceptance. Engineering verification is not contractual acceptance. Internal approval does not replace statutory approval. A department's readiness declaration does not replace technical acceptance of the systems it relies on. **The dashboard does not authorize opening.** Only the designated management authority releases a package.

### 4.3 Meeting cadence

| Meeting | Frequency | Output (with register IDs) |
|---|---|---|
| Executive Readiness Meeting | Weekly | Decisions and action log; [weekly report](../08_Schedule-and-Reporting/Weekly_Readiness_Report_Template.md) |
| Construction–Engineering Coordination | 2–3× weekly | Utilities, concealed works, turnover actions |
| Technical Commissioning Meeting | Weekly / to test schedule | Test results, deficiencies, retests |
| Departmental Readiness Review | Weekly | Department status |
| Critical Issue Review | Daily in the final readiness period | Blocker list |
| Package Release Review | Before each package | Signed release recommendation and decision |

---

## 5. Workstream plans

Each line is a plan commitment traced to register items. **Exit** is the evidence that closes the workstream for Package A.

| WS | Objective | Key deliverables (MRR IDs) | Exit for Package A | Critical dependency |
|---|---|---|---|---|
| 01 | Complete, inspect and formally turn over Package A areas | Approved schedule (CON-001); room/area scope (CON-002/003); concealed-works procedure and ceiling hold points (CON-005/006); defect register (CON-009); turnover certificates and as-builts (CON-007/008) | Turnover certificate per area; no open critical defect | Approved schedule (IG-006) |
| 02 | Permanent utilities available and verified for the package load | Electrical + EPSS (UTL-001/002); domestic CW incl. low zone (UTL-003); HW and return (UTL-004/005); CHW (UTL-006); drainage/STP/telecom (UTL-007..009); capacity vs load (UTL-010) | Utility readiness record with capacity evidence for each service | Utility dates (IG-008) |
| 03 | Know exactly what is installed and whether it matches approved design | Asset/system inventory (MEP-001); design references (MEP-002); hot-water riser, kitchen and guestroom verification (MEP-003..005); decision before replication (MEP-006); elevators (MEP-007); fire protection inventory (MEP-008) | Inventory reconciled to approved schedules; hot-water design decision recorded | Approved MEPF design (IG-010) |
| 04 | Prove systems work individually and together | Commissioning plans (TNC-001); pre-commissioning and individual tests (TNC-002/003); performance (TNC-004, 008–010); integrated tests (TNC-005); defects/retests (TNC-006); acceptance (TNC-007) | Signed commissioning reports; 16 integrated tests passed or formally dispositioned | Utilities on (TL-122/123) |
| 05 | Life safety satisfied and approved | Approval requirements (FLS-001); alarm, suppression, pump, emergency lighting, EPSS interfaces (FLS-002..006); procedures, teams, drills, accessibility (FLS-007..009) | Authority approvals; test and drill records; no critical deficiency | Statutory matrix (IG-016/028) |
| 06 | Every Package A room and supporting area accepted | Room list (RMS-001); per-room completion and tests (RMS-002..008); housekeeping release (RMS-009); public/BOH areas (RMS-010) | Each room: all [checklist](../05_Guestrooms-and-Facilities/Guestroom_and_Facility_Acceptance_Checklist.md) lines Pass with evidence | Package A scope (IG-003) |
| 07 | Guest and hotel systems working and supported | Network/Wi-Fi, PMS/POS, locks, CCTV/access, BMS, backup/cyber, vendor support (ITB-001..007) | UAT records, support agreements, recovery plans | Telecom availability (UTL-009) |
| 08 | Each department able to operate | Owners (OPS-001); checklists (OPS-002, 120 rows); SOPs (OPS-003); interfaces (OPS-004) | Department readiness record signed by GM | Manpower (IG-018) |
| 09 | Engineering can operate and maintain from day one | Organization/on-call (ENG-001); asset register, tagging, criticality, PM plans (ENG-002..004); O&M, spares, contracts, procedures (ENG-005..008) | [Engineering readiness checklist](../04_Engineering-and-Commissioning/Engineering_Operational_Readiness_Checklist.md) complete | Equipment schedules (IG-009) |
| 10 | Right people, competent, in place | Manpower vs actual (HRT-001); training matrix (HRT-002); practical competency (HRT-003); critical positions (HRT-004) | Critical positions filled; competency recorded (attendance is not competency) | Complement (IG-018) |
| 11 | Legal prerequisites met | Applicability confirmed (REG-001); submissions to approvals (REG-002); 15 requirement categories | Certificates/permits on file for Package A | Compliance confirmation (IG-028) |
| 12 | Supplies, spares and contracts available | Opening inventory (PRC-001); critical deliveries (PRC-002); suppliers/emergency procurement (PRC-003) | Required vs available quantities met for Package A | Procurement tracker (IG-023) |
| 13 | Safe, secure property while construction continues | Separation plan (SSR-001); PTW/LOTO/hot work (SSR-002); security/incident/medical (SSR-003) | Approved plan in force | Areas under construction (IG-005) |
| 14 | Prove operations under realistic conditions | Trial programme (TRL-001); guest journey (TRL-002); failure simulations (TRL-003); emergency simulations (TRL-004) | Trials passed, deficiencies closed ([trial plan](../06_Hotel-Operations/Operational_Trial_Plan.md)) | Rooms accepted, staff trained |
| PGM | Decisions and control | Coordinator, release authority, opening date, definitions, risk method, cadence, decision log, records, package scope (GOV-001..012) | Package A Release Review held with all five conditions assessed | Management decisions |

---

## 6. Integrated master timeline

Source: [Integrated_Master_Timeline.csv](../08_Schedule-and-Reporting/Integrated_Master_Timeline.csv). It has 6 planning windows and 50 activities, each linked to readiness items, with predecessor/successor logic checked by the tool.

**Dates are the brief's indicative windows (§7.1), not commitments. Durations have not been estimated and the critical path has not been calculated.** Both wait for the approved construction schedule (IG-006). When it arrives, the windows are replaced with sourced dates and the critical path is computed.

| Window (indicative) | Focus | Gate / milestone |
|---|---|---|
| 28–30 Nov 2026 | Mobilization, document collection | Plan and registers issued (this revision) |
| 1–15 Dec | Decisions, records, joint inspections, procedures | **TL-118 Baseline Review complete** |
| 16–31 Dec | Package A construction, concealed-work releases, utilities on, priority tests, statutory submissions | Utilities available (TL-122/123) |
| 1–15 Jan 2027 | Performance and integrated tests, commissioning acceptance, turnover, room acceptance, authority inspections | Systems accepted (TL-134); approvals received (TL-140) |
| 16–31 Jan | Training, SOPs, drills, inventory, trials, housekeeping release | **TL-157 Package A Release Review** |
| Feb 2027 | Controlled opening, handover to FMIS/FWIS | **TL-160 Package A opening (authorized)** |

**Critical-path candidate chain (logic only, to be confirmed by calculation):**

```text
Decisions + records (TL-102/105/106/107/108/109) → Baseline gate TL-118
  → Utilities on TL-122 → Water/HW/CHW TL-123 ─┐
  → Pre-commissioning TL-125 → FLS tests TL-126 ┼→ Performance TL-130 → Integrated TL-131 → Defects TL-133 → Acceptance TL-134
  → Package A construction TL-120 ──────────────┴→ Room acceptance TL-136 → Trials TL-155
  Statutory submissions TL-128 → Authority approvals TL-140
  All of the above + drills TL-152 → Release Review TL-157 → Opening TL-160
```

**Holiday-period exposure.** The 16–31 Dec window depends on permanent utilities being live (TL-122). Construction's Pre-Operations Readiness Timeline (TL-106) must say which tests finish before the holidays and which carry into January. Any carry-over moves TL-130 → TL-157 directly.

---

## 7. Engineering concerns and how they will be closed

Detail: [Technical Review and Integrated Testing Plan](../04_Engineering-and-Commissioning/Technical_Review_and_Integrated_Testing_Plan.md). All are **reported, not verified**.

| Concern | Plan | Timeline |
|---|---|---|
| Hot-water return lines reportedly missing in Level 4 kitchens and guestrooms; riser layout (15 × 8 floors, common bottom return) unconfirmed | Approved design and hydraulic calculation → joint site comparison → engineer-of-record decision recorded before ceilings close and before replication in other towers | TL-108 → TL-111 → TL-112 → TL-121 |
| Hot-water temperature/circulation performance | Test procedure with design-sourced criteria; measure supply/return, ΔT, flow, balancing, recovery at remote outlets | TL-113 → TL-130 |
| Low-zone cold/hot water | Confirm zones, sources, pumps, controls; test remote/critical outlets | TL-123 → TL-130 |
| Chilled water for initial rooms | Confirm Package A rooms; plant, balancing, dP, flow, FCU response, BMS alarms | TL-102 → TL-123 → TL-130 |
| Elevators | Inventory and required cars; certification; emergency functions | TL-132 → TL-131 |
| Concealed MEPF | Hold-point procedure and joint inspection before ceiling closure | TL-110 → TL-121 |

No temperature, ΔT, pressure, flow or capacity limit is set in this plan. Criteria come from the approved design, specifications, standards and competent engineering review.

---

## 8. Readiness control system

| Control | How it works |
|---|---|
| Single source of status | The Master Readiness Register holds the only status for each requirement. Other registers link to it by ID |
| Evidence classes | Verified fact / reported / assumption / proposal / open question / N/A / verified complete / accepted. Nothing becomes "Accepted" without evidence, verifier, approver and date |
| Status set | Brief §9.1 plus Not Provided / To Be Confirmed / Pending Verification. Never defaulted to In Progress |
| Automated checks | `por_tool.py validate` checks IDs, controlled values, links, evidence rules, dated-with-basis, cycles, timeline logic and risk-method gating. A failing register is not reported |
| Reporting | `por_tool.py dashboard` and the Excel workbook are generated from the registers. Bands are kept separate (accepted, verified, reported, in progress, blocked, not started, unknown) and every percentage shows its denominator |
| Change control | New record → SRC row → gap update → register update → [Change History](Change_History.md) entry naming who authorized it. Conflicts are kept side by side until the responsible authority resolves them |
| Handover to operations | Accepted assets go to FMIS. Room status, restrictions and residual defects go to FWIS, via the [Final Operational Handover Checklist](../09_Phased-Opening-and-Handover/Final_Operational_Handover_Checklist.md) |

---

## 9. Risks and issues

Register: [Master_Risk_and_Issue_Register.csv](../07_Compliance-and-Risk/Master_Risk_and_Issue_Register.csv). It holds 12 candidates, R-001 to R-012. They are deliberately **unrated** until the risk method is adopted (TL-104); the checker blocks ratings before then. Candidate priorities from the brief are kept separately: Critical for R-001, R-004, R-005 and R-010; High for the rest.

---

## 10. Management decisions required

| ID | Decision | Needed for |
|---|---|---|
| MD-001 | Exact opening date | Every committed date |
| MD-002 | Rooms and floors in Package A | Room acceptance, CHW scope, staffing |
| MD-003 | Outlets and amenities operating initially | Package A/C scope, utilities, F&B readiness |
| MD-004 | Areas still under construction at opening | Separation plan |
| MD-005 | Services shared with existing NUSTAR operations | Capacity verification |
| MD-006 | Master Readiness Coordinator | All control activities |
| MD-007 | Release authority per package | Condition C5 |
| MD-008 | Existing Construction turnover/commissioning schedule? | Avoiding duplicate dates |
| MD-009 | Residual-defect acceptance process | Release with conditions |
| MD-010 | Escalation route | Blocker resolution |
| MD-011 | Approve status/evidence/risk definitions | Register validity |
| MD-012 | Record confidentiality and storage | Founder decision 2026-11-30: package published to the FDG repository. Formal management position still to be recorded |
| MD-013 | Adopt pre-punchlist entry criteria E1–E10 and punch categories A/B/C (added Rev 1.1, 2026-12-05; raised in Rev 2) | Issuing GS-POM-005-A; deferral rules (with MD-009). Brief for management: `00_Project-Control/Management_Decision_Brief_MD-013_IG-035.md` |

---

## 11. Definition of success

The program succeeds when: scope and date are confirmed; all facilities and systems are identified; construction turnover is traceable; utilities are verified; critical MEPF systems are commissioned and accepted; fire and life safety and statutory approvals are in place; Package A rooms and facilities are accepted; departments are staffed, competent and trialled; Engineering has documents, tools, spares and procedures; each package has documented acceptance; critical risks are resolved or controlled within authority; management has the evidence to authorize; and handover to operations is complete and controlled.

---

## 12. Controlled document set

| ID | Document | Location |
|---|---|---|
| GS-POM-001 | Pre-Opening Master Plan (this, Rev 1; Rev 0 brief retained) | `00_Project-Control/` |
| GS-POM-002 | Master Readiness Register | `02_Baseline-and-Gaps/` |
| GS-POM-003 | Integrated Master Timeline | `08_Schedule-and-Reporting/` |
| GS-POM-004 | MEPF Commissioning Register (+ Utility and MEPF System registers) | `04_Engineering-and-Commissioning/` |
| GS-POM-005 | Construction and Turnover Register | `03_Construction-and-Turnover/` |
| GS-POM-006 | Guestroom and Facility Acceptance Register + checklist | `05_Guestrooms-and-Facilities/` |
| GS-POM-007 | Departmental Readiness Register | `06_Hotel-Operations/` |
| GS-POM-008 | Regulatory Compliance Register | `07_Compliance-and-Risk/` |
| GS-POM-009 | Manpower and Training Matrix | `06_Hotel-Operations/` |
| GS-POM-010 | Master Risk and Issue Register | `07_Compliance-and-Risk/` |
| GS-POM-011 | Phased Opening Release Register + Opening Authorization Checklist | `09_Phased-Opening-and-Handover/` |
| GS-POM-012 | Management Readiness Dashboard (Markdown + workbook) | `08_Schedule-and-Reporting/` |
| GS-POM-013 | Source Document Inventory + audit summary + request list | `01_Source-Documents/` |
| GS-POM-014 | Information Gap Register + Baseline Summary | `02_Baseline-and-Gaps/` |
| GS-POM-015 | Management Decision Log | `00_Project-Control/` |
| GS-POM-016 | Operational Handover Register + Final Handover Checklist; Post-Opening Deficiency Register | `09_Phased-Opening-and-Handover/` |
| GS-POM-005-A | Contractor Pre-Punchlist Self-Inspection kit: procedure, 203-check library, logs, field app (added Rev 1.1, 2026-12-05; issued in Rev 2) | `03_Construction-and-Turnover/Pre-Punchlist/` |

**Rev 1.1 note (2026-12-05):** §10 and §12 now list MD-013 and GS-POM-005-A, which were added after Rev 1 was issued. Gap IG-035 (heat pump arrangement) and request REQ-053 were added in Rev 2.1. Nothing else in Rev 1 changes.

## Revision history

| Rev | Date | Change | By |
|---|---|---|---|
| 0 | 2026-11-30 | Consolidated brief / execution specification | Founder |
| 1 | 2026-11-30 | Master plan issued: executive summary, phased strategy, RACI, workstream plans, 50-activity timeline, engineering closure plan, control system, decisions. Readiness unverified pending project records | Claude Code |
