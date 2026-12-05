---
document_id: FWAIS-IND-KANNA-LP-2026-12-02
title: KANNA English Landing Page — Extracted Intelligence for FEIS, FBPOIS and Nex
status: EXTRACTED_VENDOR_CLAIMS / PROPOSED_PATTERNS_NEED_OWNER_REVIEW
owner: FWAIS
target_systems: FEIS, FBPOIS, FMIS, FWIS, Nex
extends: FWAIS-IND-KANNA-2026-11-08
source: https://lp.kanna4u.com/en (public marketing page, read without login)
source_read_date: 2026-12-02
---

# KANNA English Landing Page — Extracted Intelligence

**Disposition: EXTEND** the existing [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA Competitive Workflow and Field UX Study]]; do not duplicate it. That study already covers reusable templates, evidence-first photos, provenance, approval send-back, offline capture, AI voice/OCR, the dashboard and MCP. This note records **only what the landing page adds**: vendor identity, market positioning, scale and outcome claims, the feature names it advertises beyond the study, and customer proof.

**Evidence rule:** every statement below is a **VENDOR CLAIM — NOT INDEPENDENTLY VERIFIED** unless marked otherwise. A marketing page is not proof of a capability, a plan tier, an audit or a customer result. No account was created, no trial started and nothing was installed or purchased. A tracking parameter on the supplied link (a Facebook ad-click identifier) was **not** sent and is **not** stored here.

## 1. Vendor identity and channels

| Item | Extracted | Tag |
|---|---|---|
| Product | KANNA Project Management ("Project Management & Site Reporting") | FACT — page title |
| Operator | **Aldagram Inc.** (footer "© 2026 Aldagram Inc."; page links to an "About Aldagram" page) | FACT — page footer |
| Languages of this landing page | English, Indonesian, Thai (`/en`, `/id`, `/th`) | FACT — page links |
| Platforms | Web, iOS and Android apps; "PC, mobile and tablet"; Google Chrome recommended | VENDOR CLAIM |
| Acquisition path | Reached through a paid social ad click (the supplied link carried an ad-click identifier). The page is a campaign landing page with **Get Overview** and **Free Trial** calls to action. | INFERENCE |
| Review listing | Capterra listing linked | FACT — page link |
| Trial | "14 day free trial" for the mobile app | VENDOR CLAIM |

## 2. Positioning and messaging (useful for FDG product language)

- Headline: **"Simple, Secure AI Powered Project Management and Site Reporting."** Sub-line: **"Less Guesswork. More Control. Total Project Clarity."**
- Value pillars: **One Source of Truth** (replace emails, chats, spreadsheets), **Works Everywhere** (online or offline "on-site, underground or in the field"), **Built For Teams**, **Fully Customisable** (workflows, report forms, data fields).
- Four headline capabilities: **Real-Time Visibility**, **Integrated Communication** (project-based chat and document sharing replacing group chats), **Smarter Reporting** (digitise paper forms, capture signatures/photos/data at the site), **Gantt & Scheduling** (drag-and-drop with automatic dependency updates).
- Benefit set: **Robust Workflow** (stages and statuses that mirror the real process), **Flexible Forms** (templates from existing formats, controlled inputs, auto-calculations, e-signatures), **Intuitive Design**, **Multiple Views** (list, board, calendar), **Smart Component** (control every field type: text, numbers, dates, photos, signatures), **Organised Data** (bulk import; export reports to Excel for analysis, sharing and compliance).
- Industries named: Construction (multi-site, real-time visibility), Manufacturing (schedules, digitised quality control), **Utilities** (remote infrastructure, offline reporting), **Real Estate & Rental** (property portfolios, inspection reports).

## 3. Advertised feature names not in the 2026-11-08 study

The footer feature index lists: Project Dashboard, Project Calendar, Project List, Task Management, Project Board, **Sub-Project**, **Gantt Chart**, Calendar, Photos & Documents, Security, **Punch Listing**, **S-Curve**, Photo Report, Photo Verification, Reporting, Custom Report, Approval Flow, AI MCP, AI OCR, AI Assistance, AI Voice Reporting, In-House Chat. *(FACT — page navigation; capability depth and plan availability NOT TESTED.)*

New relative to the earlier study: **Sub-Project hierarchy, Gantt with automatic dependency updates, S-Curve progress, Punch Listing, in-house project chat, board/list/calendar views, bulk data import, Excel export.**

## 4. Scale, outcome and trust claims

| Claim on page | Tag | Reliability note |
|---|---|---|
| "Trusted by 100,000+ companies in 100+ countries" | VENDOR CLAIM | Unverified; count basis and "company" definition unknown. |
| "155,000 Projects Tracked" | VENDOR CLAIM | Unverified. Note the mismatch scale vs. the 100,000-company claim (≈1.5 projects per company). |
| "80% decrease in report creation time" | VENDOR CLAIM | No method, sample or baseline shown. Do not reuse as an FDG benchmark. |
| "99.99% platform uptime" | VENDOR CLAIM | No SLA or measurement period shown. |
| "90%+ customer satisfaction" | VENDOR CLAIM | No survey basis shown. |
| "ISO27001 certified"; "unlimited number of users per project" | VENDOR CLAIM | Certificate scope, body and date not shown. Verify before any trust comparison. |
| Four quoted testimonials (job titles only, first name plus initial) | VENDOR CLAIM | Curated marketing quotes. |

**Customer stories named on the page:** Lutley Windows (United Kingdom — eliminated lost paperwork, more reliable invoicing, office productivity, planned and repair works), **Watford Control x Edison** (Thailand — manual processes to a centralised single-data system), **Hitachi Elevator (Thailand) Co., Ltd.** (Thailand — on-site efficiency and sales collaboration). Their case-study pages were **not** read. *(FACT — page text; outcomes unverified.)*

**Regional signal:** KANNA's proof points and language set concentrate on **Thailand, Indonesia, the UK and Japan** (the iOS store link is the Japan storefront). No Philippine customer or Filipino-language page appeared. *(INFERENCE — from this one page.)*

## 5. Implications for FDG (proposals for owner review — nothing here is approved)

| Target | Observation | Proposed action | Boundary |
|---|---|---|---|
| **FBPOIS / FMIS / FWIS** ([[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|Evidence-to-Clearance contract]]) | KANNA sells *capture once → report* and *forms with controlled fields, e-signatures and auto-calculation*. This validates the Evidence-to-Clearance direction. | Keep reports generated from the same source records; do not add a second report-entry step. Reuse the "controlled field types" idea as validation rules on existing FDG forms. | Do not copy KANNA's schema or assume plan features. Role/authority rules stay with [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04_User_Roles/FBPOIS-ROLE-0004 - Workflow Authorization Matrix|FBPOIS-ROLE-0004]] (Draft). |
| **FEIS construction management** ([[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0002 - Capture Once Reporting and Progress Architecture|FEIS-CM-0002 capture-once reporting]]) | Sub-Project hierarchy, Gantt with auto-dependencies, **S-Curve** and **Punch Listing** are standard expectations buyers see advertised. | Check whether FEIS-CM already specifies punch lists, S-curves and dependency-aware scheduling; log any missing item in the improvement backlog rather than building it now. | Documentation review only; no implementation authorised. |
| **Nex** | KANNA ships an **AI MCP** interface and AI voice/OCR/assistant as headline features. | Treat as a competitive reference for an agent-facing interface. Nex remains agent-neutral and provider-replaceable; any MCP surface must follow FDG security and approval gates. | Do not depend on KANNA's MCP for FDG engineering authority (already stated in the earlier study). |
| **FBIS / selling** | Messaging pattern: three-word promise, "replace chats/emails/spreadsheets", industry tiles, trial CTA, outcome numbers. | Reuse structure ideas for draft FDG copy; never reproduce unsupported statistics. Claims must follow the FBIS claim-approval gate. | Draft only; no publishing or advertising without explicit authority. |
| **Positioning gap** | The page is generic project management across industries. It does not state *engineering verification*, *operational clearance* or *building/plant maintenance authority*. | FDG differentiation: evidence tied to **clearance and accountable sign-off**, not just reporting. Do not claim this as a verified market gap until a wider competitor scan supports it. | INFERENCE. |

## 6. Not done and open items

- Not read: KANNA feature pages, pricing, terms, privacy policy, case studies, Capterra reviews, app-store listings, blog. These are on other hosts (`www.kanna4u.com`, Capterra, app stores) not opened in this pass.
- Not tested: any product behaviour, trial, plan limits, offline mode, ISO 27001 certificate, or the claimed MCP. No competitor price list was obtained.
- Next smallest valuable step: read the KANNA pricing and plan-feature pages and the Capterra reviews (public), then record plan gating for **Photo Verification, Approval Flow, AI MCP and offline mode**, so FDG does not benchmark features that sit behind a higher plan.

## Wikilinks

- [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA Competitive Workflow and Field UX Study (parent)]]
- [[19_FWAIS — FDG Workflow Automation Intelligence System/FWAIS_Wiki_Index|FWAIS Wiki Index]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001 Evidence-to-Clearance]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/06_Incremental_Release_and_Patch_Governance/FBPOIS-L1A-0001 - Concern-to-Clearance First Working Baseline|FBPOIS-L1A Concern-to-Clearance Baseline]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/04_User_Roles/FBPOIS-ROLE-0004 - Workflow Authorization Matrix|FBPOIS-ROLE-0004 Workflow Authorization Matrix]]
- [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0002 - Capture Once Reporting and Progress Architecture|FEIS-CM-0002 Capture-Once Reporting and Progress]]
- [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0000 - Construction Management Master Index|FEIS Construction Management Master Index]]
- [[11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-002_FDG_Social_Platform_Launch_Content_Engine_Blueprint|FBIS claim and publication gate]]
