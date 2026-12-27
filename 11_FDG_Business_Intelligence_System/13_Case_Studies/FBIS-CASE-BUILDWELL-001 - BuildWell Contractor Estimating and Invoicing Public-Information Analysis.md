---
document_id: FBIS-CASE-BUILDWELL-001
title: BuildWell Contractor Estimating and Invoicing Public-Information Analysis
status: Research evidence; not an FDG standard; not build authorization
classification: External product benchmark (public-information functional analysis)
owner: FBIS Business Intelligence (case studies); consumers FEIS QTO, FPJIS, FDG Business Platform
created: 2026-12-14
capture_date: 2026-12-09
source_scope: Public pages of buildwellapp.com, its public privacy policy, and its public App Store and Google Play listings
change_policy: Additive only; do not rewrite existing FDG knowledge; treat vendor claims as claims
---

# FBIS-CASE-BUILDWELL-001 — BuildWell Contractor Estimating and Invoicing Public-Information Analysis

> **Plain-language summary.** BuildWell is a phone-first app that lets a US contractor describe a job by voice, text and photos, and get a priced, signable estimate that later becomes an invoice the client can pay from a link. Its key design idea is a strict split: **the AI decides *what work and how much*, but real data decides *what it costs*, and the human confirms before anything is sent.** This dossier records how it appears to work from its public pages, which general ideas matter for FDG's later projects, and what FDG must not copy.

## 1. Purpose and status

Record, in a form a future collaborator (human or model) can act on without re-researching, what BuildWell's public pages say about how it works, as background on general **patterns** for projects that follow FBPOIS. It is evidence, not a requirement. Nothing here approves, schedules or authorizes any FDG build. It follows the benchmark convention used by [[08_FEIS_Engineering_Intelligence_Systems/04_Solar_Energy_Intelligence/FEIS-SOLAR-0008 - SurgePV Benchmark and Evidence Register|FEIS-SOLAR-0008 (SurgePV)]] and [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|the KANNA study]].

Evidence labels: **[observed]** stated on a public page or visible in a public response; **[inferred]** reasoned from observed facts, not stated by the vendor; **[unknown]** not visible without an account or the app itself. Vendor marketing is a claim, not verified performance.

## 2. Capture method and limits

- **Method:** functional and architectural analysis of **public** material only. No account was created, no app was installed, no login or paywall was passed, no network traffic was intercepted, no code was decompiled. The sign-in page was fetched only to read its public HTML shell. `robots.txt` allows all agents. About 12 page fetches plus 1 sitemap read, on 2026-12-09.
- **Terms of Service (effective 2026-12-25, read 2026-12-27; earlier versions not checked):** they cover the app and its web pages, and bar reverse engineering, scraping, copying, and using the services to build a competing product. Read these pages by hand, and do not open the app for design work. FDG builds from its own requirements and Philippine sources (R4, R8).
- **Read:** home, AI estimates, e-signature, client portal, online payments, deposits and progress payments, job photos and renders, pricing, AI estimator tool page, the Jobber comparison page, the privacy policy (effective 2026-12-05), the sitemap index, and the public App Store and Play Store listings.
- **Not captured:** the application itself; collapsed FAQ answers on pages other than two product pages; the unit-of-work catalog contents; the template designs; real estimate output; the other 10 head-to-head comparison pages and the guides section.
- **Site size [observed: /sitemap.xml]:** sub-sitemaps for product, industries, generators, calculators, templates, glossary, compare, academy (guides), pages and a Spanish `/es/` mirror. This is a search-led content site as well as a product site [inferred].

## 3. Product at a glance

| Item | Finding | Label |
|---|---|---|
| Vendor | Sera Studios LLC, St Petersburg, Florida, USA | observed (privacy policy) |
| Product | "BuildWell — Estimate & Invoice": iPhone, Android and web on one account | observed |
| Market | US contractors (remodel, repair and common trades); Spanish-language support | observed |
| Store signals | App Store rating shown as 4.7 from 96 ratings; Google Play "1K+" downloads | observed, captured 2026-12-09 |
| Price | $7.99 per week or $79.99 per year; one plan with every feature; 3-day free trial, card required, charged after trial | observed |
| Scope it says it does **not** do | scheduling, dispatch, CRM, payroll, time tracking, GPS, accounting | observed (comparison page) |

## 4. Functional model, as described on public pages

### 4.1 The estimate pipeline (the core idea)

1. **Capture.** Voice (transcribed on the device; vendor receives text, not audio), typed text, up to five photos, a photographed floor plan or dimensioned sketch, or an iPhone Pro LiDAR room scan whose wall lengths go into the description. [observed]
2. **Clarify.** The system asks only questions that change price, each with tap-able answers, never repeats what was said or is visible in a photo, and accepts "not sure, confirm on site", which then prints as an explicit **assumption** on the client copy instead of an invented fact. [observed]
3. **Plan before numbers.** The work is shown as ordered phases the contractor can edit, delete from, or ask the AI to change in plain words. User wording and dimensions are kept word-for-word. [observed]
4. **Itemize from a catalog.** The plan becomes line items, each a real unit of work "from its catalog" that knows its trade, labor hours and materials. [observed] → The AI selects from known building steps rather than inventing them [inferred: constrained generation against a structured catalog].
5. **Price from data, not from the model.** Materials are priced at stores near the job, checked within 30 days, each with a link to its source; labor is the **median wage for that trade in the job's metro from the Bureau of Labor Statistics**, plus the user's overhead and markup; sales tax and permit fee are user-set. [observed]
6. **Missing data is flagged, not hidden.** A material with no local price is marked; any suggested price is labelled a suggestion; **the estimate cannot be sent until every flagged price is confirmed or replaced**; the user's own price is remembered for later estimates. [observed]
7. **Edit and re-ask.** Every line, quantity, hour and price is editable, and the user can ask the AI to revise while **their edits are preserved**. [observed]
8. **Human gate.** "The AI is a tool for drafting the work, not for sending it." Nothing reaches a client until the contractor sends it. [observed]

### 4.2 Estimate → signature → invoice → payment

- **Client link, no account.** One link per document opens in any browser, in the contractor's chosen template (Classic, Headline, Banner, Statement, Minimal, Letterhead), logo and colors; it matches the PDF. [observed]
- **Signing.** Client types a name and draws a signature; accept needs both; decline is a button. The record keeps name, signature image, timestamp and **IP address**. In-person signing on the contractor's phone is supported. [observed]
- **Immutability and revision.** A sent estimate is read-only. Changing it creates a **revision that keeps the original, retires the original's link, and requires a fresh signature**. A sent document keeps the language it went out in. [observed]
- **Visibility.** View count and last-opened time per document; in-app and push notices on view, accept, decline, sign, pay, failed payment or dispute. [observed]
- **Estimate → invoice.** Created from the signed estimate with the same lines; invoices can also ask for a signature, carry up to 10 job photos, void, and be paid in full or in part. [observed]
- **Deposits and staging.** Deposit 5%–90% in 5% steps (default 30%), shown as "due now"; pay buttons charge only that amount; then the balance; or several invoices from one estimate, each listed against the estimate. Not built for formal pay applications, schedule of values, draw requests or retainage — the vendor says so. [observed]
- **Payments.** Stripe checkout (card, US bank transfer) to the contractor's **own** Stripe account; card details never touch BuildWell; BuildWell adds no fee (Stripe's 2.9% + 30¢ card, 0.8% capped at $5 bank). Zelle, Venmo, Cash App, PayPal, check and cash are listed on the invoice and recorded manually. Refunds are made in Stripe. [observed]
- **Reminders go to the contractor, never the client.** The system reminds the owner (invoice due in 2 days; 1, 7 and 14 days overdue; no estimate response after 3 days; accepted but not invoiced after a week); "BuildWell never messages your clients on its own"; sending is from the contractor's own phone. Each document can be sent at most five times. [observed]
- **Language per document, not per account.** English or Spanish set on each document; client signing and pay pages follow the document; the contractor's free-text lines are machine-translated for the printed copy. [observed]
- **Export.** PDF, image, and CSV (step, type, item, quantity, unit, unit price, amount, then totals). [observed]
- **Photos and renders.** Up to 5 photos to start an estimate, up to 10 kept as reference (not printed), up to 10 printed with an invoice; AI renders of a finished room from a before photo after 3–5 clarifying questions, refinable by sentence, attached as a Before/After page; the vendor tells users a render is an illustration, not a design. Projects act as a per-job folder. [observed]

## 5. Services BuildWell names on its public pages

Names below are **[observed]** in the public privacy policy's processor list or stated on other public pages, as read on 2026-12-09. The grouping is FDG's. FDG did not look inside the app.

| Purpose | Named services |
|---|---|
| Hosting, database, sign-in and files | Railway; Supabase |
| AI | Anthropic Claude (estimating, scoping); Google Gemini (estimating, questions, logos); OpenAI (reading plans, renders, images) |
| Price data | SerpApi and BigBox (retail price lookups); BLS median wages |
| Payments and subscriptions | Stripe; RevenueCat; Superwall; Apple and Google billing |
| Messaging and app updates | Twilio (SMS); Expo (push, updates) |
| Analytics and errors | PostHog (analytics, web session replay); Sentry; AppsFlyer, Meta and TikTok (ad attribution) |

- Voice is transcribed on the device; photos are resized and lose their GPS data before any AI use. [observed]
- The web app and the mobile app share one account. [observed]
- The vendor says it uses different AI providers for different jobs. [observed]
- **Price lookup is by ZIP or store, and sends no client or contractor identity** to the price providers [observed]. Which retailers the providers cover is **[unknown]**.
- Data lifecycle [observed]: deleted documents sit in "Recently Deleted" 30 days; temporary AI working data deleted within 30 days; account deletion deletes data but keeps payment records for tax/dispute periods; document links are signed and expiring; AI data sharing can be turned off, which stops new AI work but leaves saved documents.
- A data model for this kind of workflow (FDG's own sketch, not a finding about BuildWell): Account → Business profile → Clients → Projects → Estimates (versioned, language, template) → Lines (unit-of-work ref, trade, hours, materials, price source and age) → Invoices (staged, deposit %) → Payments (method, amount) ; Signatures and view events attached to documents; a price memory per contractor.

## 6. Business model

- Single plan, all features, trial-first. The published prices work out to about $34.6 a month on the weekly plan and $6.67 a month on the annual plan. [observed price; monthly figures calculated by FDG]
- Payments monetization is **not** a payments margin: they pass Stripe cost through. Revenue is the subscription. [observed]
- The privacy policy lists AppsFlyer, Meta and TikTok for ad attribution, and the sitemap lists trade guides, templates, generators and comparisons. [observed]
- Positions itself against Jobber, Housecall Pro, Joist, QuickBooks, Buildertrend and others through 11 head-to-head comparison pages (plus "best of" and "alternatives" pages). [observed]

## 7. Strengths, limits and FDG's own rules

**Strengths worth learning from:** the AI/data split; assumptions printed instead of invented; send-gate on unconfirmed prices; immutable sent documents with revision and link retirement; link-not-login clients; owner-only reminders; lineage estimate → invoice → payment; per-document language.

**Limits for a Philippine user [from its public pages]:** it uses US data (BLS wages, US retail prices, US bank transfer); the vendor says it does not do scheduling, accounting or formal pay applications; the vendor says AI output "can be wrong"; job photos and details go to the AI providers its privacy policy names; prices come from third-party lookup services. FDG did not test estimate quality.

**Rules for FDG's own design (not findings about BuildWell):** check the licence or terms of every price source before using it; get consent and send the least data possible before a client photo goes to an outside AI model, consistent with [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803]] and [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0804 - Client Data Breach Prevention and Recovery Release Gate|FSIS-0804]]; review FDG's own trial and renewal terms under [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602]].

## 8. FDG reuse map (REUSE → EXTEND → MERGE → REPLACE → NEW)

FDG already has the estimating substrate; BuildWell is mainly a **workflow and trust-pattern** reference, not a missing engine.

| BuildWell pattern | FDG existing asset | Action | Notes |
|---|---|---|---|
| Quantities from drawings/photos/plans | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0000 - FDG Engineering QTO Architecture|FEIS-QTO-0000]], [[Projects/Active/FDG QTO BOQ Estimate Toolkit/README|QTO BOQ Estimate Toolkit]] | **EXTEND** | FDG QTO is engineering-grade and sheet-aware; BuildWell is conversational capture. Reuse its clarifying-question rules, not its estimation. |
| Unit-of-work catalog (trade, hours, materials) | BOQ/estimate engines in [[Projects/Active/FDG Construction Management Professional Toolkit/README|Management Pro]], [[Projects/Active/FDG Construction Scheduling and Cost Controls/README|Scheduling & Cost]] | **EXTEND** | Needs a Philippine catalog and local price/wage sources; candidate sources are **[unknown]** and need an FEIS owner decision. |
| AI proposes, data prices, human confirms | FDG principle "evidence over assumption" ([[README]]) | **REUSE** as design rule | Make "cannot send with unconfirmed price" a validation-contract rule. |
| Printed assumptions ("confirm on site") | RFI/assumption tracking in QTO ([[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|QTO master index]]) | **REUSE** | Already FDG-shaped. |
| Immutable sent documents + revision + link retirement + signature record | [[Projects/Active/FDG Construction Lifecycle Workspace/README|Construction Lifecycle Workspace]], [[Projects/Active/FDG Construction Procurement and Materials Control/README|Procurement]] | **EXTEND** | Add versioned acceptance and the signature audit record (name, signature, time, source address). |
| Client link, no account, view tracking | [[Projects/Active/FDG Business Platform/README|FDG Business Platform]] account and billing patterns | **EXTEND** | Respect tenant isolation per FSIS-0804; links must be signed and expiring. |
| Estimate → invoice → deposit → balance lineage | FBIS payment lineage: [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS_PayMongo_Phase_1_Case|PayMongo Phase 1 case]] | **EXTEND** | Stripe ACH is US-only. Philippine rails (cards, GCash, Maya, QR Ph) via a replaceable provider interface. |
| Owner-only reminders (system never contacts the client) | FDG selling rule: draft/propose, do not send without authority (`CLAUDE.md`) | **REUSE** | Same principle; adopt as a product rule. |
| Per-document language | FDG documents (English/Filipino/Cebuano as needed) | **NEW** (small) | Per-document locale on the document, not per account. |
| Trial-first, weekly/annual plans | [[Projects/Active/FDG Business Platform/README|Business Platform]] modular subscription | **ADAPT** after FLIS review | Auto-renewal terms need consumer-trust review. |

**Do not copy:** BuildWell branding, copy text, template designs, screenshots, catalog contents, or its price data; no scraping of any retailer. The lesson is the workflow, not the artifact.

## 9. Open questions (all **[unknown]** until a trial or demo)

1. Real estimate quality and error rate on Philippine-style jobs (CHB, rebar, formwork, electrical per PEC).
2. How the unit-of-work catalog is structured and how large it is.
3. Whether price age and source are stored per line or only displayed.
4. What the "fair-use limits" on AI are.
5. How revisions are numbered and how signature validity is bound to a version.

A trial would require creating an account and adding a payment card; **that is not done.** The terms bar using the services to build a competing product, so a trial for FDG's estimating work needs BuildWell's written consent or a legal opinion first (R8).

## 10. Sources (captured 2026-12-09; paraphrased, none reproduced)

- https://buildwellapp.com/ and `/product/ai-estimates/`, `/product/e-signature-app/`, `/product/client-portal/`, `/product/online-payments/`, `/product/deposits-and-progress-payments/`, `/product/job-photos-and-renders/`, `/pricing/`, `/ai-estimator/`, `/compare/buildwell-vs-jobber/`, `/privacy`, `/sitemap.xml`
- App Store listing id 6816240249; Google Play `com.buildwell.app`

## 11. Connected FDG knowledge

- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-RE-0001 - Post-FBPOIS Reuse Map from BuildWell and DizLog|Post-FBPOIS reuse map]] (this study's cross-product synthesis)
- [[11_FDG_Business_Intelligence_System/13_Case_Studies/FBIS-CASE-DIZLOG-002 - DizLog Cloud ERP Public-Information Analysis|DizLog dossier]]
- [[11_FDG_Business_Intelligence_System/06_Business_Architecture/FBIS-ARCH-CBC-001 - FDG Common Business Core Architecture|FDG Common Business Core]]
- [[11_FDG_Business_Intelligence_System/11_FDG_Business_Intelligence_System_Master_Index|FBIS Master Index]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]] (the product these follow)

> **Knowledge path:** [[FDG Ecosystem|FDG Ecosystem]] → [[11_FDG_Business_Intelligence_System/13_Case_Studies/13_Case_Studies_Master_Index|13 Case Studies Master Index]] → this document

> **Wording reviewed 2026-12-27.** Statements about named companies and people were checked against the FDG legal line and reworded where needed. The change list is in [[22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0802 - Named-Company Study Wording and Project Claims Review 2026-12-27|FAIS-LCA-0802]].
