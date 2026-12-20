# FDG Creative Studio — Creative & Communication Capability

**Status:** Approved Capability Direction  
**Date:** 2026-10-02  
**Domain:** FPIS — Platform Experience & Design Intelligence  
**Type:** Shared embedded platform capability  
**UI Name:** FDG Creative Studio  
**Capability Description:** Creative & Communication Capability  
**Naming principle:** FDG-powered, provider-neutral

---

## Naming Standard

The canonical **user-facing UI name is:**

**FDG Creative Studio**

Do not label the user-facing workspace:

- AI Studio
- Generative AI Studio
- Model Studio
- OpenAI Studio
- Provider-specific Studio
- FDG Creative & Communication Studio

The broader phrase **Creative & Communication Capability** may be used internally in architecture, governance and documentation to describe scope, but the visible product/module name remains **FDG Creative Studio**.

### Rationale

Users should experience a capability and workflow, not a model/provider brand.

The UI name shall remain stable even when the underlying provider changes.

Recommended separation:

`UI: FDG Creative Studio`

→ `Capability Layer: Creative / Communication / Assistant`

→ `Provider Adapter Layer`

→ `OpenAI / Runway / Higgsfield / Local Model / Future Provider`

Provider names may appear only in authorized administrative, diagnostics, cost, provenance or configuration views where technically relevant.

## Purpose

Define a reusable **FDG Creative Studio** that can be embedded inside FDG business, engineering, service, marketing, CRM, project and future enterprise platforms.

The concept is inspired by the pattern of putting creation and communication capabilities directly inside the operational product so users do not have to leave the platform to create content, prepare media, communicate with customers, or invoke an assistant.

This document defines the FDG interpretation of that pattern. It does not copy another product's branding, layout, commercial claims or provider dependencies.

## Core Principle

**Create where the work happens.**

The Studio should understand the authorized business or engineering context already present in the platform and use that context to help produce governed outputs.

Example:

`Customer / Project / Product / Campaign / Service Context`

→ `FDG Creative Studio`

→ `Create / Review / Approve / Publish or Use`

→ `Evidence / Provenance / Performance / Reuse`

## Architectural Position

The Studio is **not** a new top-level intelligence system.

It is a shared FPIS experience capability that may be consumed by other FDG systems.

Recommended architecture:

`FDG Platform / Module`

→ `Authorized Context Layer`

→ `FDG Creative Studio`

→ `Provider Adapter Layer`

→ `Image / Video / Voice / Language / Future Providers`

→ `Governed Output Library`

The platform owns the workflow and business context.

The provider is replaceable.

## Capability Areas

### 1. Visual Creation

Potential capabilities:

- image generation
- image editing
- product/brand visual generation
- marketing posters
- social-media assets
- engineering/business presentation visuals
- concept mockups
- before/after visuals
- tenant-branded imagery
- controlled remastering / enhancement

### 2. Video Creation

Potential capabilities:

- short-form campaign videos
- product/service explainers
- project walkthroughs
- engineering demonstrations
- property/business showcase videos
- animated dashboard/product demonstrations
- image-to-video
- narrated presentation videos
- reusable scene/template workflows

### 3. Voice & Communication

Potential future capabilities:

- outbound/inbound assisted calling
- scripted customer follow-up
- appointment or booking calls
- voice notes / narration
- text-to-speech
- call summaries
- communication history
- approved follow-up workflows

Voice/calling capabilities must remain permissioned, disclosed where required, and subject to applicable legal/privacy requirements.

### 4. FDG Assistant Workspace

The Studio may expose Nex or an authorized FDG assistant as a contextual workspace for:

- drafting
- ideation
- campaign planning
- product descriptions
- business communication
- proposal support
- engineering/client explanation
- content transformation
- workflow guidance
- approved action initiation

The assistant is not a substitute for domain authority.

### 5. Content / Asset Library

The Studio should preserve a reusable governed library of:

- images
- videos
- voice/audio
- approved text/copy
- templates
- prompts/instructions where appropriate
- brand assets
- project assets
- campaign assets
- generated variants
- approved final outputs

Each asset should retain provenance and version history.

## Studio Experience Pattern

A strong default desktop experience may include:

- platform navigation at left
- Studio workspace as a first-class module
- capability cards for major creation modes
- central content/asset gallery
- quick-create panel
- filters such as All / Images / Videos / Audio / Favorites / Approved
- contextual assistant panel
- recent work
- approval state
- brand / tenant context
- usage / provider state where authorized
- clear provenance

This is a reusable pattern, not a fixed layout.

Each FDG product may adapt the Studio to its domain.

## Context-Aware Creation

The Studio should use existing authorized context instead of asking users to repeatedly re-enter the same data.

Examples:

### Marketing

`Customer Segment + Campaign + Product + Brand Kit`

→ Generate approved campaign concepts.

### Engineering

`Project + System + Evidence + Technical Finding`

→ Generate a client-safe visual explanation or report-support graphic.

### Service

`Service + Client + Issue + Recovery State`

→ Prepare approved communication or explanatory content.

### Business Platform

`Branch + Product + Price + Campaign Goal`

→ Create branch-specific marketing assets.

### Project Intelligence

`Project + Milestone + Progress Evidence`

→ Create stakeholder updates or visual progress summaries.

Context reuse shall respect RBAC and least-data principles.

## Brand & Experience Composer Integration

The Studio shall consume, not duplicate, the existing **Experience Composer / white-label governance**.

Relevant tenant inputs may include:

- logo
- brand colors
- typography direction
- imagery treatment
- tone
- layout preferences
- terminology
- client-facing attribution

Generated content should inherit the active tenant experience profile where appropriate.

Protected semantics such as engineering status, financial meaning, audit states and evidence provenance shall not be altered for visual convenience.

See historical governing concept:

[[17_FDG_Platform_Intelligence_System/09_Platform_Knowledge_History/Conversation_Compilations/FPIS_FEIS_FBPOIS_Full_Conversation_Compilation_2026-09-08/02_FPIS_Experience_Governance/Experience Composer and White-Label Governance|Experience Composer and White-Label Governance]]

## Provider-Neutral Architecture

The Studio must not be hard-wired to one model or vendor.

Recommended adapter pattern:

`Studio Request`

→ `Capability Router`

→ `Provider Adapter`

→ `Selected Provider / Local Model / Future Provider`

Possible provider classes:

- image
- video
- language
- voice / speech
- calling
- search/research
- future multimodal providers

Selection may consider:

- task capability
- cost
- availability
- privacy
- quality
- latency
- offline/local availability
- tenant policy

Provider changes should not require redesigning the Studio UX or business workflow.

## Local-First / Offline Behavior

The Studio should remain useful when Internet-dependent generation providers are unavailable.

Offline-capable functions may include:

- viewing approved asset library
- using cached templates
- drafting locally where supported
- queuing generation requests
- preparing briefs
- editing metadata
- reviewing/approving existing content
- assigning work
- using local models/providers where available

Cloud-dependent creation jobs may be queued until connectivity returns.

The operational platform shall not become unusable because the Studio cannot reach a generation provider.

## Governed Creation Lifecycle

Recommended lifecycle:

`Idea / Need`

→ `Create Draft`

→ `Review`

→ `Revise`

→ `Approve`

→ `Publish / Use`

→ `Measure`

→ `Reuse / Learn`

Not every output requires formal approval, but approval rules should be configurable by content type, audience, legal risk and brand risk.

## Provenance

Every material generated asset should retain, where applicable:

- asset ID
- created timestamp
- initiating user
- user role
- source platform/module
- source project/customer/campaign
- provider/model used
- generation/edit operation
- input references
- brand/tenant profile
- approval state
- approver
- version
- publication/use destination
- superseded state
- evidence restrictions

The system should distinguish:

- generated draft
- human-edited
- approved
- published/used
- archived/superseded

## Audit & Accountability

High-impact Studio actions should be auditable.

Examples:

- external publication
- customer communication
- outbound automated call
- brand/legal approval
- generation using sensitive context
- deletion/archive
- provider change
- template/prompt governance change

Audit requirements should integrate with FAIS and the relevant domain system.

## Marketing & Growth Relationship

The Studio supports the **Marketing & Growth** enterprise function but does not replace it.

Marketing owns:

- positioning
- campaign objectives
- audience
- brand strategy
- channel strategy
- approval of marketing claims
- measurement

The Studio supplies governed creative and communication capability.

See:

[[06_Organizational_Architecture/NEX-STD-125_ENTERPRISE_FUNCTION_AND_DEPARTMENT_STANDARD|Enterprise Function and Department Standard]]

## Automation Relationship

FWAIS may orchestrate approved Studio workflows.

Examples:

- new campaign approved → create channel asset set
- new product launched → prepare approved content variants
- new project milestone → draft stakeholder update
- approved service recovery → prepare customer communication
- scheduled campaign → create/publish after approval

Automation must not bypass required human review, legal constraints or domain approval.

## Security & Privacy

Studio access must follow RBAC.

Users may only create from context they are authorized to access.

Examples:

- Marketing user should not automatically gain payroll data.
- Project user should not gain private HR data.
- Customer-service agent should not gain unrelated financial records.
- External tenant users should see only their tenant's assets.

Sensitive data should not be sent to external providers unless the applicable data policy permits it.

## Content Safety / Truthfulness

Generated content must not silently invent operational, engineering, financial, legal or compliance facts.

For factual business/engineering communication:

`Source Evidence → Approved Facts → Generated Presentation`

not:

`Prompt → Invented Claim`

The Studio may improve presentation but may not override authoritative domain data.

## UX Relationship

This capability extends:

[[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/01_Platform_Experience_Design_Intelligence|Platform Experience & Design Intelligence]]

and should follow:

[[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/03_FDG_Premium_Experience_Design_and_Implementation_Mandate|FDG Premium Experience Design & Implementation Mandate]]

The Studio should feel native to each host platform rather than appearing as a generic embedded third-party tool.

## Initial Recommended Modules

A future implementation may begin with:

1. **Create**
   - Image
   - Video
   - Copy / Documents

2. **Content Library**
   - Recent
   - Images
   - Videos
   - Audio
   - Favorites
   - Approved

3. **Brand**
   - Active tenant brand kit
   - Templates
   - approved terminology

4. **Assistant**
   - contextual Nex / authorized agent interaction

5. **Review**
   - drafts
   - approvals
   - rejected/returned items
   - publication status

Voice/calling may be added after legal, privacy, provider and workflow governance are ready.

## Future Extensions

Possible future capabilities:

- campaign planner
- social publishing
- CRM communication actions
- customer calling
- avatar/presenter generation
- 3D asset generation
- reusable campaign kits
- engineering explainer mode
- product-demo creator
- tenant-specific creative presets
- content performance intelligence
- automated localization / translation
- approval-aware publishing
- provider cost/usage management

## Non-Goals

The Studio shall not:

- replace Marketing
- replace Engineering authority
- replace Legal review
- replace CRM/business records
- become a separate employee/customer database
- bypass audit
- lock FDG into a single provider
- expose private data merely because a model can consume it
- turn every generated draft into approved/published content automatically

## Canonical Position

The **FDG Creative Studio** is a shared FPIS creative and communication capability.

It should be built once and reused across FDG products through governed configuration and provider adapters.

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[17_FDG_Platform_Intelligence_System/00_FPI_Home|FPIS Home]] → [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/00_Index|Platform Experience & Design Intelligence]] → this document

---

## Social Platform Launch & Content Engine Relationship — 2026-10-04

The Creative Studio supplies the governed creation and asset layer for the research-derived:

[[11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-002_FDG_Social_Platform_Launch_Content_Engine_Blueprint|FDG Social Platform Launch & Content Engine Blueprint]]

Relationship:

~~~text
Marketing campaign strategy
→ FDG Creative Studio campaign kit / content production
→ reusable content archetypes
→ FWAIS orchestration and connector execution
→ social channels
→ CTA / lead capture
→ FBIS commercial funnel
→ outcome measurement
→ learning
~~~

The Studio does not own campaign strategy, lead qualification, sales closure or commercial records. It owns the governed creative experience and reusable media/communication assets that those workflows consume.

Source analysis:

[[19_FWAIS — FDG Workflow Automation Intelligence System/99_Research_Source_Analysis/Transcript_03_Social_Content_Batch_Automation_and_Platform_Launch|Transcript 03 — Social Content Batch Automation and Platform Launch]]

## huashu-motion cinematic product film adapter — 2026-10-23

- [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/09_Huashu_Motion_Cinematic_Product_Film_Adapter_2026-10-23|FPIS-CREATIVE-0009 Huashu Motion Adapter]] — optional code-driven, locally rendered FDG Creative Studio film workflow for approved product and engineering explainers. Native pinned Claude/Codex project-local installer and handover at tools/creative-studio/HUASHU_MOTION_HANDOVER.md; not a new intelligence system, real facility simulation, publishing authorization or already installed runtime. FBIS/FWAIS maintain campaign ownership.

## Founder video memory: legal launch gate and evidence-linked one-page visuals (2026-10-25)

- **Commercial/privacy/paid-client project:** consult [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602 Digital Product Legal and Consumer Trust Gate]]; collect accurate business identity, privacy/consent, terms, refunds, supported claims, SDK/data minimization, accessibility/IP and actual legal/technical evidence. Missing critical evidence means `FLIS_COMMERCIAL_RELEASE_BLOCKED` for public commercial release; developer-generated policies alone do not count. Conditional scope must be assessed, not blind legal pages.
- **Complex explanation/chart/UI presentation project:** consult [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/10_FDG_ELI5_Evidence_Linked_Visual_Explanation_Skill|FPIS-UX-0010 FDG ELI5 Evidence-Linked Visual Explanations]]; use the original `fdg-eli5-evidence-visual` routing skill for one-page sourced visual summaries when appropriate, preserving complete data, accurate math, original assets, alternative accessible descriptions and domain review. Do not assume the social-video `/eli5` is an installed official plugin.
- Both video-derived ideas are in **durable FDG repository knowledge**, not a claim about account-level ChatGPT Memory or actual workstation deployment; align with FPJIS, FLIS, FPIS, FSIS and relevant project gates.


---

## 2026-10-25 — Reference-guided cinematic lesson production (video-derived enhancement)

**Intake:** Founder-supplied `videoplayback.mp4`, 16:37, 1280×720, H.264, **no audio track in uploaded file**. SHA-256 `e88f7a7f658359cb4348c71cb1cacef6e7d6eb5a25d3083b0fc29fe66fb483ed`. Review used the video's visible scenes, on-screen prompt text and UI; no spoken transcript could be verified. Keep the original video privately as source evidence, not a public GitHub asset.

**Observed transferable workflow:** story/goal brief in Claude → character and location reference set → detailed, editable Markdown production/shot-list file (e.g. `GOOD_BOY_shotlist.md` is shown in the source video) → per-scene prompts specifying subject, state, location, framing, motion, lighting and duration → generated image/video takes using Higgsfield → visual continuity checks and revisions → final assembly in a video editor. The demo is a fictional film with human/dog characters, **not a 3D engineering instructional simulation**. Specific video example scenes and copyrighted video frames are not FDG source assets.

**Source verification:** [Higgsfield Cinema Studio instructions](https://higgsfield.ai/creator-hub/help-center/tools/how-do-i-use-cinema-studio) describe reference-led scene production and reusable elements. [Higgsfield commercial output guidance](https://higgsfield.ai/creator-hub/help-center/account/who-owns-my-generations-and-can-i-use-them-commercially) permits commercial use of user-generated outputs subject to applicable terms, but does **not** grant rights to other people's source videos, examples, likenesses, music, fonts or branded works. Provider/version/pricing are dynamic; external app API, workstation install, subscriptions, rights clearance and integration remain unverified here.

**FDG reuse — extend existing Studio and FEIS, do not create another video system:**
1. Compile a short, source-linked `learning_storyboard.md` or `shotlist.md` from an **approved** FEIS concept and learner objective; use a shared visual bible for the *same equipment geometry*, component IDs, color coding, valve positions, unit systems and normal/fault states across all shots.
2. Bind each shot to explicit `source_ref`, technical claim, accepted geometry/data, visualization type (`ILLUSTRATIVE`, `CALCULATED`, `SIMULATED`), scene duration and acceptance criterion. Avoid inventing engineering numbers in image/video prompts.
3. Technical layer: authoritative FEIS numerical engine, controlled diagrams, verified BIM/CAD/3D/CFD data where applicable. Creative layer: camera direction, transitions, clean narration, captions, sound and emotional pacing. **Generative-video clips may illustrate but must not become the source of physical law, topology, component fidelity, regulated claims or test evidence.**
4. For FEIS students, append a short prediction/experiment/question with the validated answer, not just passive cinematics; provide paused/static diagram alternative and accessible transcript.
5. Make clips through an approved provider-replaceable adapter only after checking model capability, data egress, IP rights and budget. Existing [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/09_Huashu_Motion_Cinematic_Product_Film_Adapter_2026-10-23|Huashu Motion candidate]] is another potential compositing path; do not require both or install anything merely from the video.
6. Two distinct reviewer gates: qualified engineer checks claim/geometry/calculation fidelity; creative/education reviewer checks continuity, story clarity, mobile legibility, accessibility and learning question. FPJIS holds source-to-build acceptance; FWAIS controls any publishing.

**Smallest proposed bounded pilot:** one **45–60 second original centrifugal-pump learning sequence**: (A) real problem/hook, (B) labeled components, (C) flow path and impeller movement, (D) change speed and show independently validated affinity-law results, (E) fault/constraint overlay, (F) student prediction/question. Deliver source-linked shot list, editable scene files where feasible, physics-verified values, captioned MP4 and a short assessment. Compare learning comprehension and total cost per accepted lesson against a conventional static diagram. All execution still requires authorized work package, tool compatibility and engineering reviewer.

**Disposition:** `ADOPT_AS_ENHANCEMENT / SOURCE_REVIEWED_ONLY`. Existing FDG Creative Studio is the delivery capability; FEIS DCKL catalogs educational knowledge. **No creative software installed, no FDG clip rendered, no student app changed, no lesson accepted and no video copied**. Direct GitHub administrative knowledge return (not delegated worker execution).


---

## FDG Filmmaking Intelligence relationship — 2026-11-09

The Studio remains the shared creation experience and asset workflow. The new [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Master_Index|FDG Filmmaking Intelligence Master]] is its domain knowledge layer: it maintains research, reusable storytelling/production methods, continuity rules, quality criteria and measured learning.

Ownership remains distributed:
- FEXIS supplies relevant public trend/topic and external-source intelligence within its remit; it does not own film production methods.
- FBIS / Marketing & Growth owns audience, positioning, campaign objective, offer and commercial outcomes.
- FDG Creative Studio owns governed creation, assets and production experience.
- FWAIS owns approved scheduling/distribution workflows.
- FEIS and responsible domain owners validate engineering or other specialist claims.
- FLIS / FSIS govern rights, privacy and security; FAIS audits material approvals; FPJIS governs implementation and acceptance.

See [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Research_and_Learning_Standard|Research and Learning Standard]] and [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Production_Playbook|Production Playbook]]. The master is a documented domain structure, not an operational autonomous monitor or proven video-generation pipeline.

## Filmmaking Intelligence handoff and production pilot — 2026-11-09

FDG Creative Studio is the production layer in the governed chain: **FEXIS discovers. Filmmaking Intelligence understands. Creative Studio produces. FBIS measures commercial value.**

Use [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Master_Index|FDG Filmmaking Intelligence]] for research-derived methods, briefs, scripts, visual bibles, shot lists, continuity standards and production QA. The ContentCreator.com source review is [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FFI-SRC-001_ContentCreator_AI_Creator_Course_Public_Page_Review|FFI-SRC-001]]. Collaborator review and pilot acceptance are governed by [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Collaborator_Handover_2026-11-09|the FFI handover]].

Creative Studio should remain provider-neutral and own the creation experience, asset provenance and production workflow. FFI owns domain understanding; Creative Studio does not absorb the FEXIS discovery or FBIS commercial measurement mandates.


## Creative Studio production responsibility and evidence handoff — 2026-11-10

Creative Studio is the **actual production layer** in the FDG operating chain. It executes approved creative packages and produces real deliverables: images, video, audio, edits, renders, captions, thumbnails and asset packages. It preserves editable source files where feasible, asset provenance, revisions, rejected takes, provider/version information, production time, retries and actual cost.

FFI owns filmmaking understanding and reusable methods; it supplies the brief, script/story structure, visual bible, storyboard, shot plan, evidence references and acceptance criteria. Creative Studio owns production execution and output receipts. FBIS owns audience, campaign, CTA, funnel attribution and commercial measurement. FBIS results return to FFI for controlled learning; they do not make Creative Studio the commercial authority.

Canonical interface and artifact contracts: [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FFI-ARCH-001_FDG_Intelligence_to_Commercial_Creative_Operating_Model|FFI-ARCH-001]]. Production execution remains governed by [[17_FDG_Platform_Intelligence_System/07_Platform_Experience_Design_Intelligence/FDG_Filmmaking_Intelligence_Production_Playbook|FFI Production Playbook]].

## Legal line — 2026-12-21

Added by the [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|legal-line sweep]] that followed the founder's directive of 2026-12-20. R-numbers are the red lines in [[13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]]. Nothing else in this document changed.

- No call recording, call summaries or outbound calling until FLIS confirms every party's consent (R2), a basis for each contact and a working opt-out (R3).
- No avatar, voice clone or likeness of a real person without that person's written consent. Label AI content where a platform requires it or a viewer could be misled (R3, R5, R8).
