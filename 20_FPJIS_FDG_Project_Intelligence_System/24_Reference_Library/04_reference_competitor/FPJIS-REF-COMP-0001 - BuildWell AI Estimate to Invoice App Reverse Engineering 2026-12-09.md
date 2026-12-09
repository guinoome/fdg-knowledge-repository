---
document_id: FPJIS-REF-COMP-0001
title: BuildWell — Public-Surface Reverse Engineering of an AI Estimate-to-Invoice Contractor App
status: RESEARCH_INPUT — non-authoritative; proposals need owner review
owner: FPJIS (reference library) with FEIS-QTO and FBIS as consumers
source: https://buildwellapp.com/ (public marketing site, product pages, pricing, support, terms, privacy, compare, robots/sitemap, HTTP response headers); read 2026-12-09
method: black-box, public-surface only
---

# FPJIS-REF-COMP-0001 — BuildWell Reverse Engineering

**Purpose:** learn how a successful phone-first contractor estimating, e-signature, invoicing and payments product is put together, so FDG can reuse the *patterns* in the projects that follow FBPOIS (QTO/BOQ/estimate, billing, client portal, commercial validation). **Reference only — not an FDG dependency, and nothing here is approved for build.**

## 0. Method and boundary (clean-room rule)

- **Done:** read public pages and the vendor's own privacy policy (which names its processors), looked at HTTP response headers and the sitemap, and modelled the product from its published claims. Sections are tagged **FACT** (stated on a public page or header), **VENDOR CLAIM** (marketing, unverified) or **INFERENCE** (my reconstruction).
- **Not done, deliberately:** no sign-in, no account, no trial, no app install, no calls to `app.buildwellapp.com` or any API, no decompiling, no traffic interception, no authentication or paywall bypass, no scraping of private data, no contact with the vendor. The product itself (the iOS/Android app and web app behind login) was **not** run, so runtime behaviour, AI quality, price accuracy and the real data model are **unverified**.
- **IP rule:** reuse ideas and workflows, not code, copy, designs, trademarks, template layouts or its catalog. FDG builds its own implementation (Philippines edition, FDG rates and standards). The vendor's Terms include license and anti-abuse language; no part of this was tested against them beyond reading public pages.

## 1. Product in one line (FACT/VENDOR CLAIM)

**BuildWell** (operator **Sera Studios LLC**) — "AI estimates and invoices for contractors": talk or type the job, add photos, get an estimate priced from local store prices and local labor wages, send it for e-signature, invoice it, take deposits/progress payments, and get paid by card or bank. iPhone, Android and web. English and Spanish. US-focused.

## 2. Workflow reconstructed (the job-to-be-done pipeline)

| # | Stage | What the vendor says it does | Reusable FDG pattern |
|---|---|---|---|
| 1 | **Capture** | Voice, typed text, up to **5 photos**, a photographed dimensioned sketch/floor plan, or an iPhone Pro **LiDAR** room scan; scan wall lengths feed the job description | Capture-once input; ties to FEIS-QTO measurement/geometry |
| 2 | **Scope questions** | A few tap-to-answer questions that change price; won't re-ask what was said or is visible in a photo; "not sure, confirm on site" becomes an explicit assumption on the estimate | Assumption register shown to the client; fewer, price-relevant questions |
| 3 | **Plan of work** | Work grouped into phases in build order; user edits phases or asks AI in plain words *before* any pricing; dimensions and product choices preserved verbatim | Human checkpoint between plan and price |
| 4 | **Line items** | Each line is a unit of work from a built-in **catalog** (by job type: bathroom, kitchen, roofing, flooring, painting, decks, fences, plumbing, electrical…) with labor hours by trade and the materials it consumes. "AI chooses the work and quantities; real data sets the prices" | **Catalog-constrained AI**: model selects from a controlled list rather than inventing lines |
| 5 | **Pricing** | Materials matched to real products at stores near the job, price checked within 30 days, each price links to its source; labor = BLS median wage per trade per metro; then overhead and markup; missing price is flagged "suggested" and must be confirmed or replaced before sending | Price-provenance per line; block send until suggested values are confirmed |
| 6 | **Edit and iterate** | Every line, quantity, hour, price editable; AI keeps manual edits when asked for changes ("add a heated floor") | Edit-preserving regeneration |
| 7 | **Branded document** | Six designs (Classic, Headline, Banner, Statement, Minimal, Letterhead), logo, color, license number, terms, optional contractor signature; English or Spanish per document | Template/brand layer separate from data |
| 8 | **Send + client portal** | One link per document, no client login or app; client reads, types name, draws signature, accepts or declines; view/sign/pay notifications; in-person "collect signature on my phone" | Link-not-login portal; status events |
| 9 | **Signature record** | Name typed, drawn signature image, timestamp, **IP address**; "Accepted by" block printed; revisions re-sent for fresh signature; invoices can be signed too | Evidence record for acceptance (cf. FBPOIS evidence-to-clearance) |
| 10 | **Invoice** | Created from the estimate; deposit **5–90% in 5% steps (default 30%)** shown as "Due now"; remaining balance after deposit; partial payments summed; cannot record more than the balance; several stage invoices per estimate or one running invoice; marked paid when totals match | Deposit/progress billing state machine |
| 11 | **Payments** | Stripe checkout (card, US bank ACH); BuildWell adds no fee; Zelle/Venmo/Cash App/PayPal/check/cash listed or recorded manually; money goes to the contractor's own Stripe account (BuildWell "never holds your money") | Non-custodial payments; manual-payment ledger |
| 12 | **Photos and renders** | Up to 10 reference photos per estimate (not shown to client), up to 10 photos printed with an invoice, AI before-and-after renders refined by sentence and versioned | Evidence photos tied to the job record |

**Explicit non-goals (FACT):** "not formal pay applications"; for those, it points to construction-management platforms. No scheduling, crews or dispatch (compare page positions it against Jobber, Housecall Pro, Joist, Invoice Fly, SimplyWise, Contractor+, Handoff, Invoice Simple, Square Invoices).

## 3. Inferred architecture (INFERENCE unless tagged)

- **Web:** Next.js (Turbopack build, prerendered) on **Netlify** with Netlify edge cache (FACT, response headers). Strict security headers: CSP with a short allowlist (Google Tag Manager/Ads/DoubleClick only), `frame-ancestors 'none'`, `X-Frame-Options: DENY`, HSTS, `nosniff`, `Permissions-Policy` camera/mic/geolocation off on the marketing site (FACT).
- **Product backend and mobile** (FACT, from the privacy policy's processor list): **Supabase** (database, sign-in, file storage for photos/PDFs), **Railway** (server hosting), **Expo** (app updates, push notifications) → a React Native/Expo mobile app with a Supabase-backed API and a separate server on Railway. **RevenueCat + Superwall** manage subscriptions and the paywall; **PostHog** analytics/feature flags/web session replay; **Sentry** errors; **AppsFlyer, Meta, TikTok, Google Ads** attribution; **Twilio** SMS; **Esri ArcGIS** map images; **SerpApi and BigBox** for retail price lookup; **Stripe** payments; **Google Workspace** email.
- **AI providers** (FACT): **Anthropic** (estimating and scoping), **Google Gemini** (estimating, scoping, questions, logo generation), **OpenAI** (reading plans, before/after renders, image generation) — a multi-provider routing design. Photos are resized and stripped of GPS EXIF before sending (FACT).
- **Reconstructed pipeline:** `input (voice→on-device transcript, text, photos, plan, LiDAR)` → `scoping Q&A (LLM)` → `phase plan (LLM, user-editable)` → `catalog line selection + quantity/labor-hours (LLM constrained to catalog)` → `deterministic pricing (SerpApi/BigBox retail lookup by ZIP/store + BLS metro wage + overhead + markup)` → `human review gate` → `document render (6 templates, EN/ES)` → `link portal` → `Stripe`. The design choice that matters: **LLM decides what and how much; deterministic data decides how much it costs.** Speech is transcribed on-device; only text reaches the vendor (FACT).
- **Data model (INFERENCE from UI statements):** User/Business profile (logo, license no., address, terms, default markups, payment instructions, signature) → Client (name, email, phone, job-site address) → Project → Estimate (phases → lines → materials + labor hours by trade; assumptions; discount; sales tax; language per document; version) → Invoice (deposit %, stage invoices, payments[amount, method, note], status) → Signature record (name, image, timestamp, IP) → Photos/Renders (versions) → Notifications (viewed/accepted/paid).
- **Status machines (INFERENCE):** Estimate `draft → sent → viewed → accepted | declined` (re-send on revision requires new signature); Invoice `draft → sent → partially_paid → paid`, with signature as an orthogonal flag ("a signed invoice and a paid invoice are two different things").

## 4. Growth and monetization (FACT/INFERENCE)

- **Pricing (FACT):** two plans, **same features**: weekly **$7.99** or annual **$79.99** (≈$6.67/month), **3-day free trial** with card required; subscriptions sold through Apple (and Google Play) in-app; refunds handled by the store; auto-renews; AI feature usage limits "may" apply.
- **Payments:** no BuildWell fee; Stripe passes through card 2.9% + 30¢ and bank transfer 0.8% capped at $5 (vendor statement of US domestic rates).
- **Acquisition engine (FACT from sitemap/links, INFERENCE on intent):** large programmatic SEO surface — 10 sitemaps covering product pages, **~24 trade landing pages** ("{trade} estimating software"), free **generators** (estimate, invoice, quote) usable without sign-up, **templates** (Word/Excel/PDF), **calculators**, **glossary**, academy/guides, a **compare** hub vs nine competitors with "source and date for every fact", and a Spanish mirror (`/es`). Free tools capture search traffic and funnel to the paid app. Paid ads run on Google, Meta and TikTok with AppsFlyer attribution.

## 5. Trust, privacy and safety controls worth copying (FACT)

- AI data sharing is **opt-in at setup and switchable off in Profile**; saved documents survive the switch. In-app **delete account** and a stated deletion path.
- **Device permissions asked only when the feature is used** (camera, mic, location, contacts, notifications). Location is converted to a ZIP **on device**; only the ZIP is stored.
- Card/bank data never passes through its servers (Stripe checkout). Spoken audio never leaves the device.
- Honest limits in Terms: estimates are not guarantees; user must review before sending; renders are illustrations; e-signatures "generally valid in the US" but consult an attorney.
- Web session replays mask typed text, but **job photos may appear in replays** (vendor admits this) — a privacy weak point FDG should avoid.

## 6. Weaknesses and gaps (INFERENCE, to design against)

1. **US-centric**: US retail price lookup, BLS wages, US ACH/Zelle; no Philippine pricing basis (DPWH/PSA rates, local suppliers), no PHP, no Filipino language, no VAT/withholding. Needs local price sources FDG already models in the QTO/BOQ toolkit.
2. **Accuracy unproven**: no published error rates or benchmark; AI picks quantities; hidden site conditions only get scope notes. FEIS-QTO-0007 (accuracy/acceptance standard) is the right bar.
3. **Not a construction-contract tool**: no pay applications, change orders, scheduling, retention or progress billing against BOQ.
4. **Data goes to three US AI providers** plus a long processor list; "information already sent cannot be recalled".
5. **Single, subscription-only monetization** and a week-by-week trial; fragile for low-income markets.
6. **Web session replay** may capture client photos.
7. **No offline claim** beyond phone capture; not local-first.

## 7. FDG reuse mapping and proposals (owner review — not approved)

| FDG area | Pattern to reuse | Where it lands | Boundary |
|---|---|---|---|
| **QTO/BOQ estimate** | Catalog-constrained AI selecting work items; deterministic pricing with source links; "suggested price must be confirmed" | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0006 - Construction OS BOQ Cost Procurement Progress and Billing Integration Contract|FEIS-QTO-0006]], FDG QTO/BOQ Estimate Toolkit | Human engineer approves quantities; FDG Philippines rates only |
| **Provenance and review** | Per-line price provenance, assumption register, edit-preserving regeneration | [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0002 - Provenance Evidence Review and Human Authority Standard|FEIS-QTO-0002]] | AI output is a draft, never an approval |
| **Client link portal and acceptance** | Link-not-login view/sign/decline with recorded evidence | Future FDG client portal; FBPOIS evidence-to-clearance for sign-off semantics | Legal validity of Philippine e-signatures to be checked under FLIS before release |
| **Deposit/progress billing** | 5–90% deposit, balance, stage invoices, no over-recording | FPJIS payment blueprints, FEIS-QTO-0006 billing | Progress billing against BOQ, not just estimates |
| **Commercial validation** | Programmatic SEO + free generators + compare hub as a low-cost demand test | [[11_FDG_Business_Intelligence_System/11_Business_Frameworks/FBIS-BP-003_FDG_First_Payout_Commercial_Validation_Portfolio|FBIS-BP-003]] | Claims follow the FBIS claim gate; no fabricated competitor facts |
| **Privacy** | Opt-in AI sharing, on-device transcription, GPS strip, permission-on-use | FSIS-0803/0804 gates | Replace multi-vendor AI with local/provider-replaceable design where possible |

**Candidate next-project note (after FBPOIS):** an **FDG Estimate-to-Invoice for Philippine contractors** is a plausible next product *only if* validated: local price sources, accuracy against a benchmark corpus (FEIS-QTO-0007), legal review of e-signature/invoicing (BIR/VAT receipts), and a pilot with real contractors. This is a hypothesis, not a plan; the existing QTO/BOQ toolkit should be extended before anything new is created (REUSE → EXTEND).

## 8. Unknowns and next smallest step

- Unknown: real AI quality, price accuracy, data model, latency, offline behaviour, how limits work, Android parity, churn, revenue, customer base.
- Next smallest step (needs founder approval): a **30-minute black-box trial** on a throwaway account with synthetic Philippine job data to score the pipeline above against FEIS-QTO-0007, recording what works, what breaks, and which stages FDG already beats. Optionally read the nine `/compare` pages and the glossary for FBIS positioning.

## Links

- [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/00_QTO_and_Drawing_Measurement_Intelligence_Master_Index|FEIS QTO Master Index]]
- [[08_FEIS_Engineering_Intelligence_Systems/07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-0007 - Benchmark Corpus Accuracy and Acceptance Standard|FEIS-QTO-0007 Accuracy and Acceptance]]
- [[08_FEIS_Engineering_Intelligence_Systems/02_Construction_Management/FEIS-CM-0002 - Capture Once Reporting and Progress Architecture|FEIS-CM-0002 Capture-Once Reporting]]
- [[12_FDG_Security_Intelligence_System/08_Cybersecurity/FSIS-0803 - Agent Generated App Security Verification and Acceptance Pack|FSIS-0803 App Security Pack]]
- [[13_FDG_Legal_Intelligence_System/06_Corporate_and_Business_Compliance/FLIS-0602 - Digital Product Legal and Consumer Trust Release Gate|FLIS-0602 Legal Gate]]
- [[16_FDG_Building_Plant_Operations_Intelligence_System (FBPOIS)/00_Architecture/FBPOIS-E2C-0001 - Engineering Evidence-to-Clearance Product Definition and UX Contract|FBPOIS-E2C-0001]]
- [[20_FPJIS_FDG_Project_Intelligence_System/24_Reference_Library/README|FPJIS Reference Library]]
- [[19_FWAIS — FDG Workflow Automation Intelligence System/03_Industry_Intelligence/03_Global/KANNA_COMPETITIVE_WORKFLOW_UX_STUDY_2026-11-08|KANNA study (sibling external reference)]]
