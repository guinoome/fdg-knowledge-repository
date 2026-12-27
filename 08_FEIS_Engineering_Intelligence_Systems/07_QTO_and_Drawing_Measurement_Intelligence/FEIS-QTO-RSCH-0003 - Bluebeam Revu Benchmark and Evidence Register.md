---
document_id: FEIS-QTO-RSCH-0003
title: Bluebeam Revu Benchmark and Evidence Register
status: Research Benchmark - Public Information Only - Not Build Authorization
classification: External product benchmark (public-information functional analysis)
owner: FEIS QTO and Drawing Measurement Intelligence
created: 2026-12-16
capture_date: 2026-12-16
source_scope: Public pages of https://www.bluebeam.com/ rendered in a browser (home, pricing, Bluebeam Max, takeoffs and estimation workflow, security, integrations, collaboration and mobility) and its public sitemap
change_policy: Additive only; no source code, assets or copy imported
---

# FEIS-QTO-RSCH-0003 — Bluebeam Revu Benchmark and Evidence Register

> **Plain-language summary.** Bluebeam is not mainly a takeoff tool. It is a **PDF markup, drawing-management and real-time collaboration platform** used across design, construction and public-sector review, with good measurement tools and a live link from measurements to Excel. Its newest premium tier adds AI drawing review, change detection between revisions and an MCP connection that lets AI assistants read and write markups. For FEIS, Bluebeam is the benchmark for **drawing review, revision control, shared markups and data security**, while PlanSwift ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]]) is the benchmark for takeoff-to-estimate.

## 1. Purpose, labels and boundary

Labels: **[observed]** on a public Bluebeam page; **[inferred]** reasoned; **[unknown]** needs a trial, the product or the vendor. Vendor statements are claims. Public pages only, about 8, rendered in a browser. Read these pages by hand. Its General Terms and Conditions of Use (read 2026-12-27) bar reverse engineering the software, and excessive or abusive automated use such as bots, crawlers and scrapers without written permission. The cookie banner was **not** accepted. No trial, no download, no account. Effort and token estimate for building something similar: [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0004 - Takeoff and Markup Platform Build Effort and Token Estimate|FEIS-QTO-RSCH-0004]].

## 2. Product at a glance

| Item | Finding | Label |
|---|---|---|
| Products | Revu (Windows desktop) plus Bluebeam on web and mobile, sharing a cloud workspace called Studio | observed |
| Users claim | "over 4 million professionals" | vendor claim |
| Audiences | architects, engineers, GCs, subcontractors, estimators, skilled trades, MEP, energy, public sector, infrastructure, mining, residential, enterprise | observed (navigation) |
| Workflows | drawing & document management, design review & QA/QC, takeoffs & estimation, site logistics, RFIs, submittals, punch, closeout | observed |
| Regions | about 15 country sites | observed |
| Platform signals | an archived "Revu for Mac" EULA and a "Revu iPad end-of-life" page exist | observed; FDG did not confirm the current status of those editions |

## 3. Pricing and packaging [observed: /pricing, per user per year]

| Plan | Price | Adds |
|---|---|---|
| Basics | $260 | PDF create/view/edit/markup; length and area only; join (not host) Studio sessions |
| Core | $330 | Specialty 2D/3D PDF markups; perimeter, count, angle, volume; **overlay and compare drawings**; host Studio; CAD plug-ins |
| Complete | $440 | **Dynamic Fill** (fill a bounded region to create measurements and spaces); **Quantity Link** to Excel; advanced markup reports; batch hyperlinking, slip-sheeting, signatures and seals; **scripting** |
| Max | $590 (introductory, locked through 2027 renewal) | **AI integration via MCP**; AI drawing reviews; AI drawing comparisons; multi-view stitching; "Magic Markups" (duplicate as / convert to / offset); markups linked to Revit through connected sessions |

All plans include desktop, web and mobile, phone/email support, the training university and "unlimited secure centralized storage". Plans can be mixed per user. [observed]

## 4. Functional model

### 4.1 Markup and measurement engine [observed]

- Markups: text, highlighters, shapes, stamps (including dynamic stamps), vector pen, hatch patterns, legends, photo and 360° capture in markups, hyperlinks, layers, flatten, import, permanent redaction, markup translation, custom statuses.
- **Markups List**: every markup is a filterable, sortable row with custom columns and **formulas** — markups are data, not just drawings.
- **Tool Chest**: reusable saved tools with scale; tools recalibrate to different page scales/viewports.
- Measurement: length, polylength, perimeter, area, volume, depth, radius, wall area, angle/arc, count; viewports with different scales on one page; Sketch-to-Scale drawing tools.
- Takeoff to estimate: custom columns (material, price) plus **Quantity Link**, which keeps Excel cells synced with measurement markups as drawings change.

### 4.2 Collaboration and documents [observed]

- **Studio Projects**: cloud document storage with revisions and permissions. **Studio Sessions**: many users mark up the same PDF at the same time, with edits and comments tracked.
- Desktop, web and mobile stay in sync; mobile (iOS, Android) can mark up **offline** and sync later.
- Integrations: SharePoint, Box, Dropbox, OneDrive, Egnyte, Procore and others; **Studio APIs** for developers: session round-trips launched from another app, **webhooks** for Studio updates, and **markups APIs** to read and update markup status.

### 4.3 AI layer (Max) [observed; previews are vendor-labelled]

- **MCP connection** so external AI assistants (named: Claude, GitHub Copilot, AnythingLLM) can find information, create and update markups and custom columns. It integrates first with Anthropic/Claude, with others promised as they gain MCP desktop support.
- **Smart Review** (preview): scans documents for issues such as missing sheets, missing door or plumbing-fixture tags and gridline inconsistencies; output as AI markups, dashboards and trackable issues; "optimized for US-based vertical commercial construction".
- **Smart Overlay** (preview): detects design changes across disciplines and scales.
- **Stitching**: combines sheets into one continuous view. AI uses computer vision, language models and MCP; some AI features run locally, others in the cloud; admins choose which AI features a team may use.

### 4.4 Security and deployment [observed: /product/security]

Most Revu features run **locally** and data leaves the network only when a cloud feature is used. Cloud runs on AWS with multi-zone redundancy, daily backups, continuous threat detection, AES-256 at rest and TLS in transit, infrastructure-as-code. SOC 2 Type II (report under NDA), ISO 27001, GDPR DPA with standard contractual clauses, Data Privacy Framework certification. Admins can restrict cloud, Studio, web, mobile and AI per user and block external collaborators; a fully **air-gapped "Revu Offline"** edition exists. Data sent to an outside AI tool via MCP is governed by **that tool's** terms.

## 5. Inferred architecture

[inferred] A desktop PDF engine (rendering, annotation objects, measurement geometry tied to page scale) whose markups are stored as structured PDF annotations with custom metadata columns; a cloud service (Studio) that stores documents and brokers real-time multi-user sessions by synchronising markup objects rather than whole files; public REST APIs and webhooks on top of Studio; an MCP server exposing markup and document operations to AI clients; admin policy service controlling which cloud features each user may use. Rendering engine, sync protocol and conflict handling are **[unknown]**.

## 6. What FEIS should take, and what already exists

| Bluebeam pattern | FEIS anchor (existing) | Action |
|---|---|---|
| Markups as structured rows with custom columns and formulas | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0001 - Measurement Calibration Geometry and Quantity Data Contract|FEIS-QTO-0001]] | **EXTEND** — every measurement and markup a typed record with metadata, exportable |
| Overlay/compare and AI change detection between revisions | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0010 - Scope Requirement Coverage RFI and Revision Control Standard|FEIS-QTO-0010]] | **REUSE** — revision deltas must drive quantity deltas and RFIs |
| Automated design-review checks (missing sheets, missing tags, gridlines) | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0004 - Drawing Intelligence Sheet Graph Symbol and Schedule Extraction|FEIS-QTO-0004]] | **EXTEND** — sheet-graph completeness checks are a natural FDG capability; tune for Philippine drawing practice |
| MCP access to drawings and markups | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0003 - Agent Neutral QTO Adapter and Local First Runtime|FEIS-QTO-0003]], [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0011 - Cross FEIS Drawing Measurement and Provenance Reuse Contract|FEIS-QTO-0011]] | **REUSE** — FDG already plans an agent-neutral adapter; MCP is one transport, read-only first, writes need human authority ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0002 - Provenance Evidence Review and Human Authority Standard|FEIS-QTO-0002]]) |
| Real-time shared markup sessions and document projects | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0009 - QTO Workspace and Human Agent Review Experience|FEIS-QTO-0009]] | **ADAPT later** — expensive; start with single-user local-first plus export/review packages |
| Local by default; cloud features opt-in per user; air-gapped edition | [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]], [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] | **REUSE** as the data-handling model for client drawings |
| Punch, RFI, submittal workflows on drawings | [[Projects/Active/FDG Construction Lifecycle Workspace/README|Construction Lifecycle Workspace]]; KANNA punch-on-drawing pattern in [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_PRODUCT_SCOPE_SECURITY_AND_ARCHITECTURE_ADDENDUM_2026-12-14|KANNA addendum]] | **EXTEND** |

**Do not copy** Bluebeam names (Revu, Studio, Tool Chest, Quantity Link, Dynamic Fill, Magic Markups, Smart Review, Max), copy, UI, stamps or tool sets.

## 7. Open questions ([unknown])

1. Accuracy and false-positive rate of Smart Review on non-US drawings.
2. Markup storage format and how much survives export outside Bluebeam.
3. Sync and conflict behaviour of live sessions with offline mobile edits.
4. Exact MCP tool surface and permission scoping.

A trial requires an account; **not done; needs the founder's approval.**

## 8. Sources (captured 2026-12-16, paraphrased)

https://www.bluebeam.com/ · `/pricing/` · `/bluebeam-max/` · `/workflows/takeoffs-and-estimation/` · `/product/security/` · `/product/integrations/` · `/product/collaboration-and-mobility/` · `/page-sitemap.xml`

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[08_FEIS_Engineering_Intelligence_Systems/08_FEIS_Engineering_Intelligence_Systems_Master_Index|FEIS]] → [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|QTO master index]] → this document

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
