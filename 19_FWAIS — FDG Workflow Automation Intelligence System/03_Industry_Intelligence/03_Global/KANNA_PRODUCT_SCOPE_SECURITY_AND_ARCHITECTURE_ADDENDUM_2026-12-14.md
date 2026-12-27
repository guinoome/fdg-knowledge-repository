---
document_id: FWAIS-IND-KANNA-ADD-2026-12-14
title: KANNA Product Scope, Security and Architecture Addendum
status: RESEARCH_COMPLETE / PROPOSED_PATTERNS_NEED_OWNER_REVIEW
owner: FWAIS (pattern research); consumers FBPOIS, FMIS, FWIS, FPIS, FSIS, FEIS construction toolkits
extends: FWAIS-IND-KANNA-2026-11-08
created: 2026-12-14
capture_date: 2026-12-14
source_scope: Public pages of lp.kanna4u.com (English), including features, solutions and about pages
change_policy: Additive only; this addendum changed nothing in the 2026-11-08 study
---

# KANNA Product Scope, Security and Architecture Addendum

> **Plain-language summary.** The [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|2026-11-08 KANNA study]] examined KANNA's *field reporting* (templates, photos, approval, offline, AI voice and OCR). That made KANNA look like a reporting app. This addendum shows it is a broader **construction and field-project management platform** with scheduling, progress curves, punch lists on drawings, project chat and an enterprise-grade security layer, and records what those parts mean for FDG. It authorizes nothing; the earlier study's stop conditions (Issue #11 and the authority gap) still apply.

Evidence labels: **[observed]** on a public page; **[inferred]** reasoned, not vendor-stated; **[unknown]** needs an account or vendor contact. Text is paraphrased, not reproduced. No account was created, no trial started, and nothing was uploaded.

## 1. Capture method and limits

- About 14 public pages read on 2026-12-14: Gantt chart, S-curve, project dashboard, task management, sub-projects, punch listing, photo and document management, in-house chat, AI assistance, security, solutions, case-study index, company page, plus the sitemap-level feature list. Plain HTTPS fetch; the site serves complete HTML.
- Terms of Service (read 2026-12-27): they bar reverse engineering, decompiling and similar acts against KANNA. A keyword search found no clause on automated reading of the public pages.
- Not captured: pricing (not published), the Zendesk help center beyond the pages the earlier study cited, the three customer case studies' full text, the Capterra/GetApp/Software Advice reviews (linked from the site, not read), the product itself, the mobile apps.
- Language versions linked from the site: English (`/en`), Thai (`/th`), Indonesian (`/id`) and a default root whose language was not checked. [observed from language links]

## 2. Vendor and commercial picture

| Item | Finding | Label |
|---|---|---|
| Vendor | Aldagram Inc., Tokyo, with offices in Bangkok and Jakarta | observed (company page) |
| Scale claim | "over 70,000 companies in more than 100 countries" | vendor claim |
| Product | KANNA, "cloud-based project management platform for construction, manufacturing and field-based industries" | observed |
| Apps | iOS (App Store id 1516962928) and Android (`com.aldagram.kanna`) | observed |
| Trial | 14-day free trial, no credit card | observed |
| Price | **Not published.** Plan inclusions, security features, AI assistance and Sub-Projects are described as plan-dependent or optional; contact sales | observed |
| Sales motion | Demo and overview request; case studies from the UK (Lutley Windows) and Thailand (Watford Control x Edison; Hitachi Elevator Thailand) | observed |
| Personas on the solutions page | Installation manager (solar and CCTV), project manager, construction manager, facilities manager | observed |

The **facilities manager** persona and the **solar/CCTV installation** persona overlap FDG's own domains (plant operations; solar). [inferred relevance]

## 3. Capabilities not covered by the earlier study

| Area | What KANNA states [observed] |
|---|---|
| **Sub-projects** | A project can nest sub-projects (up to five levels in the Gantt view); each can have its own team, permissions, files and chat; external subcontractors can be given access to **one sub-project only**, with no view of the parent unless granted. Optional feature. |
| **Gantt chart** | Drag-to-link dependencies; four dependency types (finish-to-start default, start-to-start, finish-to-finish, start-to-finish); an alert mark when actual progress is behind plan; save a finished chart as a **template**; Excel export for a period (monthly view; dependency arrows not exported); a cross-project process view of progress and resource spread; optional **Budget vs Actual** that totals schedule and cost on the dashboard. |
| **S-curve** | Planned, actual and forecast progress as one cumulative curve, generated from the Gantt's overall-progress data; ahead shown in blue, behind in red; a **saved baseline** can be compared with current actuals; forecast finish uses the **Earned Schedule** earned-value method (days ahead/behind and gap versus plan). |
| **Project dashboard** | One screen of project overview, cost summaries and phase-by-phase progress, aggregated from the timeline. |
| **Punch list on drawings** | Pin an instruction or defect to an exact point on a PDF drawing; each pin becomes a linked item with owner and status; tapping an item jumps to its pin. |
| **Photos and documents** | Cloud store per project with custom folder structures; comments added at upload; revised drawings or specs become available to everyone immediately. |
| **Project chat** | Group chat per project including partner and subcontractor companies; mentions; read receipts; shared photos and documents "never expire" and are **saved automatically to the project folder**; start-of-day and end-of-day site reports can be submitted from a phone. |
| **Task management** | Assign, track and set due dates; a due date triggers reminder notifications. |
| **AI assistance** | In-app contextual help; availability and plan inclusion are not published. |

## 4. Security and administration layer [observed: /features/security]

KANNA sells four **independently selectable** controls aimed at large enterprises that include subcontractors:

1. **Two-factor authentication** with an authentication code.
2. **Device restrictions**: administrators limit which devices may access an account.
3. **IP address restrictions**: allow only approved addresses such as an office or a site.
4. **Audit logs**: per-user history of logins, project updates, photo additions and member changes, searchable by administrators.

The vendor says pricing for these varies by configuration. Whether any is enforced server-side beyond the described behavior, retention periods, and export formats are **[unknown]**.

## 5. Inferred architecture

```text
Mobile (iOS/Android) + web
        │
Multi-tenant project tree: Company → Project → Sub-project (≤5 levels), each node with members and permissions
        │
        ├─ Files: photos, PDF drawings, documents (folders, comments, server timestamps, photo verification)
        ├─ Forms: custom report templates → report PDFs → approval flow
        ├─ Schedule engine: tasks + dependencies (FS/SS/FF/SF) → progress → dashboard → S-curve (Earned Schedule) → baseline
        ├─ Collaboration: project chat → auto-filed to project folder; reminders and notifications
        └─ Admin: 2FA, device allow-list, IP allow-list, audit log
Separate: nightly company-dashboard aggregation (from the 2026-11-08 study); AI voice, OCR, assistant; MCP interface
```

All of this is **[inferred]** from feature descriptions. Back-end stack, cloud region, database and tenancy isolation are **[unknown]**.

## 6. What is new for FDG (patterns, not requirements)

| KANNA pattern | Why it matters | FDG anchor | Suggested action |
|---|---|---|---|
| **Scoped access for subcontractors at sub-project level** | FBPOIS and construction work involve contractors who must not see the whole site or plant | [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04_User_Roles/FBPOIS-ROLE-0004 - Workflow Authorization Matrix|FBPOIS-ROLE-0004]] (Draft) | **EXTEND**: add "external party scoped to one work package" as a role-model case for owner review; server-enforced per [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]] |
| **Four independently selectable security controls (2FA, device, IP, audit log)** | A ready checklist for FDG's enterprise tier | [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0805 - JWT Session Revocation and Account Deletion Gate|FSIS-0805]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] | **REUSE** as acceptance checklist; decide which are default-on for plant data |
| **Plan vs actual vs forecast with Earned Schedule, baselines and "today" line** | Gives FDG construction toolkits a defined, standard progress-forecast method | [[Projects/Active/FDG Construction Scheduling and Cost Controls/README|Scheduling and Cost Controls]], [[Projects/Active/FDG Construction Lifecycle Workspace/README|Lifecycle Workspace]] | **EXTEND**: specify forecast method and baseline versioning; verify the maths with FDG's own tests, not KANNA's claims |
| **Punch list pinned to exact points on a drawing** | Natural fit for FBPOIS location/asset context | [[Projects/Active/FBPOIS/README|FBPOIS spatial interface (concept only)]], [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-L1A-0001 - Concern-to-Clearance First Working Baseline|FBPOIS-L1A baseline]] | **EXTEND** after the L1A baseline works; a pin must link to a Concern record, not become a second record type |
| **Project chat auto-filed to the project folder, with read receipts** | Reduces evidence loss from personal messaging apps | FWIS logbook and shift turnover in [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/01_FWIS/01_FWIS_Master_Index|FWIS master index]] | **ADAPT**: capture decisions into the record, not a general chat product |
| **Start-of-day and end-of-day reports from the field** | Same cadence as shift turnover | FWIS shift turnover prototype ([[Projects/Active/FWIS/README|FWIS]]) | **REUSE** as comparison |
| **À la carte feature entitlement (security, sub-projects, AI)** | Packaging precedent | [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] | **ADAPT** |
| **Trial 14 days, no card** | A trial without a card is simpler for the customer | [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]] | FDG's own trial terms need the FLIS-0602 review; for a trial that asks for a card see [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-BUILDWELL-001 - BuildWell Contractor Estimating and Invoicing Public-Information Analysis|FBIS-CASE-BUILDWELL-001]] |

**Do not copy** KANNA branding, copy, UI layouts, template designs or screenshots. KANNA is a benchmark, not a dependency, as the earlier study states.

## 7. Updated open questions

1. Real enforcement of KANNA's security controls and its audit-log retention and export (**[unknown]**).
2. Whether the Gantt, S-curve and dashboard figures reconcile with source records when data is incomplete (the earlier study's "missing is unknown, not zero" rule applies).
3. Price per user or per project (**[unknown]**; contact sales). A trial requires an account and is **not done; needs the founder's approval**.
4. Whether sub-project access can be time-limited and revoked with an audit trail.

## 8. Sources (captured 2026-12-14)

`https://lp.kanna4u.com/en` and `/en/features/` pages: gantt-chart, s-curve, project-dashboard, task-management, sub-projects, punch-listing, photo-and-document-management, in-house-chat, ai-assistance, security; `/en/solutions`, `/en/about-aldagram`, `/en/casestudy`. The 2026-11-08 source list remains in the original study.

## 9. Connected FDG knowledge

- [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA Competitive Workflow and Field UX Study (2026-11-08)]]
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-RE-0001 - Post-FBPOIS Reuse Map from BuildWell and DizLog|Public-information reuse map (BuildWell, DizLog, KANNA)]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]]
- [[19_FWAIS — FDG Workflow Automation Intelligence System/README|FWAIS README]]

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[19_FWAIS — FDG Workflow Automation Intelligence System/README|FWAIS]] → [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA study]] → this document

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
