---
title: "FEIS-CM-RSCH-0003 — Nova Flex Full-Stack Engineering Agent, Public-Information Analysis and FDG Positioning"
document_id: FEIS-CM-RSCH-0003
version: 1.4
corrected: 2026-12-28
created: 2026-12-26
author: FDG — Founder-directed capture
status: Initial Baseline
classification: Public-information functional analysis (not reverse engineering)
viewed: 2026-12-26 from a Philippine location on https://novaflex.tech
pinned_commit: 5270073
---

> **Relationship.** Nova Flex (Mohammed Zaki Uddin LLC, a Wyoming limited liability company) is an external, third-party, pre-launch AI engineering workspace. It is a **benchmark reference** for FDG Project Operations OS ([[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]]), FDG Construction OS, [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]], [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0004 - Arka360 Philippines Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0004]] and the FDG discipline kernels. No Nova Flex code, content, or branding is incorporated in FDG.

> **Legal-line discipline.** This record is a public-information functional analysis. FDG did not download the app (not yet in the Microsoft Store), did not create an account, did not open private areas, did not test the app, did not probe for security, and did not copy Nova Flex drawings, forms or copy. Access was limited to public marketing, documentation and legal pages, honoring the site's `/robots.txt` (ClaudeBot and the catch-all `*` are both explicitly allowed at `/`, user and API areas are disallowed and were not touched) and the site's `agent:instructions` meta tag advising use of its `/.well-known/search` endpoint. Observation period: 2026-12-26. Nova Flex's Terms of Service treat its website as part of its "Service", and its Acceptable Use Policy forbids copying, extracting or reverse engineering its instructions, skills, calculators or models. This record does none of that, and FDG must not. See [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] for R1 (method and terms), R3 (personal data), R4 (copying), R5 (public statements about third parties) and R8 (contract and terms).

## 1. One-liner and viewed state

Nova Flex positions itself (vendor wording, viewed 2026-12-26): "The world's first AI for engineers." It is an AI drafting and design workspace for buildings and site engineering, designed to take a brief or an architect's IFC/DWG/DXF and issue drawings, calculations, schedules and authority forms for a licensed engineer to review and sign. The vendor explicitly disclaims that it is itself an engineering firm.

FDG makes no judgment on the "world's first" claim; several AI AEC entrants exist, each defining "AI for engineers" differently. The claim is recorded here as the vendor's own.

## 2. Access path and compliance

- **Access:** public pages read in the desktop app's browser pane and with `curl` from this PC, with no sign-in. Some `curl` requests set a user-agent label naming `ClaudeBot`. They were not Anthropic's crawler, so do not reuse that label; use the client's default.
- **`/robots.txt` (dated 2026-12-04 by the vendor):** names ClaudeBot and most known AI crawlers at `Allow: /`. Disallows `/s/`, `/share/`, `/workspace/`, `/auth/`, `/account/`, `/device/`, `/api/`, `/zen/`, `/stripe/`. FDG touched none of those paths.
- **`agent:instructions` meta on the home page:** "Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown." Endpoint: `https://novaflex.tech/.well-known/search?q={query}`. FDG used it to find the legal pages, then read them directly. A later pass the same day fetched 88 calculator, library and blog pages at a low rate and found the same tags on every one; it did not use the search address.
- **Terms of Service and Acceptable Use Policy:** read after first publication (corrected 2026-12-26). The Terms (last updated 2026-12-24, Wyoming law) define the website, console, accounts, billing, credits, gateway and storage as the "Service". The policy that forms part of them forbids, among other things, copying, extracting or reverse engineering the Service's instructions, skills, calculators or models, security testing without written permission, and bulk requests that burden the Service. FDG's reading is that low-volume reading of public pages is not on that list; this is not legal advice.
- **Not performed:** account creation, file download, app install, workspace use, API probing, security scanning, or copying any drawing, form or artwork into this repository or an FDG product.

## 3. Legal entity, registered details and contact

| Item | Observed value | Source |
|---|---|---|
| Legal entity | Mohammed Zaki Uddin LLC, a Wyoming limited liability company, doing business as Nova Flex | `/legal/terms-of-service` |
| Mailing address | Chicago, Illinois, United States; the full address is in the terms | same |
| Founder and CEO | One person, named on the page | `/about` |
| Primary contact | `contact@novaflex.tech` | `/about`, `/legal/*` |
| Social channels | Instagram, Facebook, LinkedIn, YouTube (names only, not profile IDs recorded) | `/about` footer |
| Merchant of record | Stripe, Inc. and Stripe Payments Europe, Ltd. | `/legal/subprocessors` |

FDG did not independently verify the company's filing status or officers.

## 4. Product state and availability

| Item | Observed state |
|---|---|
| Launch state | **Pre-launch on the Microsoft Store.** `/download` reads "Coming to the Microsoft Store" with an "Email me the link" waitlist; no distributable binary is offered on the website. |
| Supported OS | Windows 10 and Windows 11, 64-bit, graphics card not required |
| Supported OS not listed | macOS, Linux, iPadOS, Android, iOS |
| Web application | Named in the Terms ("desktop and web applications"); FDG did not sign in |
| Mobile / field surface | None disclosed |
| Distribution channel | Windows app through the Microsoft Store (not yet listed); a web application is also named in the Terms |
| Locales | 18: English, Chinese (zh, zht), Korean, German, Spanish, French, Italian, Danish, Japanese, Polish, Russian, Ukrainian, Arabic, Norwegian, Brazilian Portuguese, Thai, Turkish. **No Filipino (fil, tl), no Bahasa Indonesia, no Vietnamese, no Malay.** |
| Public pages in sitemaps | Main sitemap: 83 English pages (185 with locale copies): 6 core pages, a tools index with 38 tool pages and 13 wire-gauge sub-pages, a library index with 24 category pages. Separate sitemaps list 19 docs pages, 22 blog posts plus the blog index, and 50 steel-shape pages under the steel beam sizes tool. |
| First market signal | Dubai (DEWA, Dubai Municipality, Dubai Civil Defence authority forms) is the only country-specific authority set presented on the Work page. |

Interpretation (FDG, dated): on 2026-12-26 the Windows app was not yet downloadable, and the site offered a sample project in the browser (described in §18).

## 5. Pricing, plans and billing

| Plan | Price | Projects | Storage | AI credits / month | Model routing | Status |
|---|---|---|---|---|---|---|
| Free | $0 | — | — | 0 | — | Available |
| Go | $20/mo (first month $1 with code `NEW1000`) | 5 | 20 GB | 200 | BYO Google AI Ultra, ChatGPT, Claude Code or GitHub Copilot, or AI key, or Nova Flex credits | Available |
| Pro | $99/mo | Unlimited | 100 GB | 6,000 | Same as Go | Available |
| Teams | Not stated | Shared workspaces, seat management, one invoice | — | — | — | Coming soon |
| Enterprise | Not stated | — | — | **No token charge if the firm has its own LLM gateway**; custom quote | SSO, private model routing, custom standards libraries, signed agreement | Coming soon |

Billing details:

- Currency: US dollars, with separate rupee prices for buyers in India (Go ₹1,899 and Pro ₹9,299 a month). Stripe Managed Payments is the merchant of record and adds tax at checkout. The vendor therefore already uses regional pricing.
- Payment methods: cards, wallets and local payment methods through Stripe, as the vendor states. FDG did not open the checkout, so it does not know whether GCash, Maya or bank transfer are offered in the Philippines.
- Cancellation: month to month, cancel anytime.
- Refunds (per `/legal/refund-policy`): used credits non-refundable; unused plan credits and top-ups refundable if not satisfied, on email request; EU/UK 14-day right of withdrawal applies, with the "started service" carve-out; Microsoft Store purchases are refunded through the Store.
- Credits: plan credits reset monthly and do not roll over; top-ups do not expire while the account is open; plan credits are consumed before top-ups; deleting the account forfeits remaining credits.

No Philippine price is published.

## 6. Capability inventory by discipline (vendor claims)

Recorded from `/` and `/work`. Each row is a vendor claim unless marked "observed on the Dubai villa set".

### 6.1 Architecture
Walls, doors, windows, floors, roofs, stairs, curtain walls, rooms with finishes; room program drives the layout; toilets and exits counted from occupant load.

### 6.2 Structure
Columns, beams, braces, slabs, footings under wind and seismic loads; analyzed and resized until every member passes. US codes: AISC 360 (steel), ACI 318 (concrete), ASCE 7 (wind and seismic), light-frame wood.

### 6.3 Mechanical, electrical, plumbing
- HVAC: heating and cooling loads, design-day simulation, ventilation (ASHRAE 62.1), psychrometrics, air handlers and coils, duct sizing and fan power, hydronic pipes and pumps, chillers and cooling towers, stair pressurization.
- Plumbing and drainage: drainage and vent sizing (IPC), cold and hot water by fixture units, stormwater and detention, septic tanks, grease interceptors, sumps, booster pumps.
- Fire and life safety: sprinkler hydraulics (NFPA 13), standpipes and fire pumps (NFPA 14 and 20), egress, building height and area, occupancy separations (IBC).
- Electrical: conductor sizing, voltage drop and demand (NEC), panel schedules, short-circuit current and arc flash (IEEE 1584).

### 6.4 Steel and rebar detailing
Connections, shop and general-arrangement drawings, CNC files, cut lists, bar bending schedules.

### 6.5 Site and civil
Survey, ground surfaces, roads, pads, grading, drainage, water and sewer connections.

### 6.6 Authority submissions
"The set an authority asks for, on its own forms: drawings, schedules, calculation books and the applications. **Dubai comes first, for DEWA, Dubai Municipality and Dubai Civil Defence.**"

### 6.7 Drawings and mechanical parts
Plans, sections, elevations, schedules, sheet sets; 2D drafting of mechanical parts in DWG, DXF, PDF.

### 6.8 Model output
"Full IFC. Families and relationships preserved." Native `.rvt` listed as "coming soon".

### 6.9 Coming next (vendor-stated roadmap)
Mechanical engineering (parts and assemblies, drawings, parts lists), native `.rvt` output, cost take-off, voice prompts.

### 6.10 Observed on the Dubai villa set (`/work`)
75 documents for one villa (G+1 + service block), **vendor states "Issued for the engineer's review"**, December 2026:

| Discipline | Drawings | Forms | Calculations |
|---|---:|---:|---:|
| Electrical | 10 (E-001 → E-501) | 6 DEWA forms | 5 (E-CALC-01 to E-CALC-05) |
| HVAC | 14 (H-001 → H-502) | — | 1 (heat load report and calculation book) |
| Plumbing and drainage | 17 (P-001 → P-502) | 2 (DEWA water application, LPG letter) | 3 (water demand, hot water, calculation book) |
| Fire | 12 (F-001 → F-502) | 2 (Civil Defence application, scope letter) | 3 (alarm design submittal, calculation book, systems required) |
| **Total** | **53** | **10** | **12** |

The set is the only project example on the public site. Vendor states the authority forms are "the authorities' own, filled in by Nova Flex" and attaches the disclaimer that Nova Flex is not affiliated with or endorsed by DEWA, Dubai Municipality or Dubai Civil Defence.

### 6.11 Jurisdictions and codes
Vendor states coverage for: US codes (IBC, IRC, NEC, NFPA, ASCE 7, ACI, AISC, IPC), the Saudi Building Code, UK drainage. Vendor states: "When your project's code isn't covered yet, Nova Flex tells you which code it used instead." The Philippines is not named.

## 7. Product architecture (from `/docs/*`)

Nova Flex exposes a customization and workflow model that closely resembles the Claude Agent SDK pattern. FDG makes no claim about the underlying implementation.

| Layer | Observed shape |
|---|---|
| **Project workspace** | Local on the engineer's PC; project files, chats and memory synced to Nova Flex cloud (Cloudflare R2). "Working copy leaves your computer once safely stored, and comes back when you open the project again." |
| **Agents** | A **project lead** sequences work across disciplines; **discipline specialists** own a discipline across levels or the whole building, can inspect other disciplines' information, and can delegate independent calculation or research. |
| **Customize layer** | Four sections under `Customize`: **Plugins** (add capabilities; can bundle skills, rules and connections; load from folder or ZIP), **Connections** (online services and local programs), **Skills** (reusable natural-language task guidance, no coding), **Rules** (standing guidance with user or project scope). |
| **Providers** | BYO AI. Supported examples: Google AI Ultra, ChatGPT, Claude Code, GitHub Copilot. Or route through Nova Flex's own gateway and pay with credits. |
| **Engineering methods** | Loadable per-discipline guidance (information to collect, applicable checks, calculation approach, modelling considerations, expected records). |
| **Capabilities and editors** | Calculators, model editors, drawing tools, document workflows; combined by task. Local editing by hand is preserved alongside agent-driven prompts. |
| **Discipline packages** | Work unit and handover artifact: model or source files, calculations, schedules, drawings, assumptions, input sources, check results, unresolved findings, interfaces. |
| **Review and coordination** | Project lead reviews each package; coordinates building-and-site federation; final federation review records what was checked, model pairs, and gaps. |
| **Standing discipline** | "Assumptions shown"; "unchecked items never marked as passed"; "the engineer keeps the judgement, the agent does the hours." |
| **Open file formats** | IFC (preserved families and relationships), DWG, DXF, PDF. Files stay on the user's own computer; only the AI working set syncs. |

## 8. Tech stack (from `/legal/subprocessors`, dated 2026-12-24)

Recorded verbatim category and provider from the vendor subprocessor list.

| Provider | Role | FDG observation |
|---|---|---|
| Cloudflare, Inc. | Hosting, CDN, network security, **R2 object storage** (chats, session history, project files) | Primary cloud; no AWS compute named |
| PingCAP, Inc. (**TiDB Cloud**) | Accounts, workspaces, plans, credits, usage records | Distributed MySQL-compatible database |
| Stripe, Inc. (and Stripe Payments Europe, Ltd.) | **Merchant of record** (Managed Payments); payment, tax, receipts, billing | US + EU presence, global tax handled at checkout |
| Amazon Web Services, Inc. (SES) | Sign-in codes and service emails | N. Virginia |
| Upstash, Inc. | Rate limiting, short-lived counters (Redis) | N. Virginia |
| Functional Software, Inc. (Sentry) | Crash and error reports | Stored in Frankfurt |
| PostHog, Inc. | Product analytics | **Starts 2027-01-22** — not live at the viewed date |
| Google LLC (Google Analytics) | Web statistics (opt-in only) | — |
| Hostinger International Ltd. | Contact-mailbox | — |
| Cloudflare Turnstile | Bot protection on forms | — |
| AI model routing | **Anthropic, OpenAI, Google** | Only when using Nova Flex credits; BYO keys bypass this |

AI-provider data handling (as the vendor states): Anthropic deletes within 30 days and does not train on the data; OpenAI retains abuse logs up to 30 days and does not train unless the customer opts in (vendor says they do not); Google (Gemini API, paid) keeps prompts and context 55 days for abuse detection and does not use them to improve products.

The PostHog start date fits the vendor's stated 30 days' notice before adding a subprocessor, so it says nothing about how mature the product is.

### 8.1 What the product is built from (their third-party notices)

Source: `/legal/third-party-notices` and the notice file it links, viewed 2026-12-26. The vendor publishes it to meet the licences of the software it ships. It lists OpenCode under "open-source projects Nova Flex is built on", then about 1,900 components by the counts in its own section headings (the largest: 766 JavaScript, 446 in CAD Flex, 267 Rust, 203 Python, 198 in BIM Flex). FDG read the engineering-relevant entries, not every one.

| Part in Nova Flex | Original project (public repository) | Licence | Repository created |
|---|---|---|---|
| Agent harness | OpenCode (`sst/opencode`; repository address from GitHub, not from the notices) | MIT | 2025-04 |
| CAD Flex (2D drafting) | CADCraft (`storytold/cadcraft`, libraries in `storytold/craft-libs`) | Apache-2.0 | 2026-10 |
| BIM Flex (BIM authoring, Revit file reading) | BIMCraft (`IPedrax/BIMCraft`) | Apache-2.0 | 2026-10 |
| Civil Flex | CivilCraft (`getcadcraft/civilcraft`, tool server `getcadcraft/mcp`) | Apache-2.0 | 2026-10 and 2026-11 |
| Detail Flex (steel and rebar) | DetailCraft (`getcadcraft/detailcraft`) | Apache-2.0 | 2026-10 |
| IFC viewing and editing | IFC-Lite (`LTplus-AG/ifc-lite`) | MPL-2.0 | 2026-01 |
| IFC engine, model checks, clash | IfcOpenShell (`IfcOpenShell/IfcOpenShell`) | LGPL-3.0 | 2015 |
| 3D geometry | Open CASCADE (`Open-Cascade-SAS/OCCT`) | LGPL-2.1 | 2020 |
| Energy simulation | EnergyPlus and OpenStudio | BSD-style with naming clauses | |
| Air flow between rooms | CONTAM (NIST) | public domain | |
| Office documents | BetterOffice (`openooxml/betteroffice`), eigenpal docx editor (`eigenpal/docx-editor`) | Apache-2.0 per the notices; GitHub cannot classify the second | 2026-07 |

- Engineering libraries listed include WNTR, pandapipes and PySWMM (water and storm networks), pandapower (electrical networks), fluids, CoolProp and PsychroLib, PyNite and Kratos (structure and soil), ezdxf and acadrust (DXF and DWG), and PROJ (map coordinates).
- Code ported into their free calculators: drainage sizing from `amdghedy/openBIMstudio`; joist span, header span and psychrometrics from `vul-os/kerf`. Both are MIT.
- **Checked by FDG on 2026-12-26:** each repository named with a path above, and the two calculator sources, is public. GitHub reports the licence shown, except for EnergyPlus and the eigenpal editor, which it cannot classify. OpenStudio and CONTAM were not checked. FDG has not reviewed or run any of the code. The "Craft" repositories describe themselves as clean-room work; that is their claim.
- **For FDG:** the same parts can be taken from their original sources under their own licences, which is not copying Nova Flex. The "Craft" programs are under three months old on GitHub. Licence duties (LGPL, MPL, naming and trademark clauses) need a check before any use; see [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]] §21.

## 9. Legal and compliance surface

### 9.1 Mandatory site-wide disclaimer
Every public page carries, at the footer: *"Nova Flex is an AI drafting and design tool, not an engineering firm. Designs it drafts are for review: a licensed engineer or architect checks and approves them before they are used for permits or construction."* This is a recommended pattern and FDG should adopt an equivalent disclaimer on any FDG product that drafts or sizes life-safety or regulated work.

### 9.2 Acceptable Use Policy (notable clauses)
From `/legal/acceptable-use`, dated 2026-12-24 (vendor wording paraphrased by FDG):

- No reselling, sublicensing, sharing, giving away credits, API access or the account; no running a service for others on top of the gateway.
- Must not run the gateway from software other than Nova Flex; must not extract, scrape or relay model access.
- Must follow Anthropic, OpenAI and Google provider usage policies.
- No security probing, no bypass of authentication or rate limits.
- No illegal content; no content that infringes copyright, trade secrets, privacy or other rights.
- Explicit prohibition on fake professional credentials, forged seals or stamps, impersonation.
- **Explicit professional-use clauses:** must not create or imitate a licensed professional's seal, stamp, signature or licence number; must not issue work as certified, approved or checked when it was not; must not falsify or alter calculations, test results, certificates, inspection records or permit documents; must not design, hide or recommend changes that defeat life safety (structural, fire protection, smoke control, egress, electrical, gas, water).
- Must not use drawings, models, specifications or calculations the user has no right to use; must not strip authors' names, title blocks or ownership notices.
- No general file-hosting abuse of cloud storage.
- No reverse-engineering of the Service's instructions, skills, calculators or models; no jailbreaking the assistant.
- Nova Flex monitors cloud content (chats, session history, project files, gateway requests, usage, sign-in activity) with automated tools and human review on signal; local-only work is not reviewed.

### 9.3 Privacy
- No under-18 use.
- Encryption in transit; workspace separation; rate limiting; monitoring.
- Deletion leaves backups within 90 days.
- GDPR rights, California 45-day response, UK ICO path.

### 9.4 Refunds
Covered in §5. Includes a clean statement for the EU/UK 14-day right-of-withdrawal interaction with digital services.

## 10. Observed differentiators (vendor framing)

Vendor positions the product as changing the input (brief, sketch, PDF) while **keeping the output the same as traditional practice** (DWG, IFC, PDF, schedules, calculation reports, permit documentation). FDG observes:

1. Users can bring their own AI subscription or key and pay the model provider directly; the plans also include credits.
2. A project lead with discipline specialists, extended by skills, rules, plugins and connections. Their notices name OpenCode, an open-source agent harness, as what the product is built on (§8.1).
3. Local-first file posture with cloud sync for AI work only is a privacy-forward posture.
4. Life-safety AUP clauses are stronger than typical AEC SaaS language and align with [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] R5.
5. The `agent:instructions` meta tag and the markdown search endpoint are designed for agent clients, not web visitors; this is forward-looking SEO and explains why a lot of ranked content exists on the public site.

## 11. What FDG did not observe or verify

| Area | State on 2026-12-26 |
|---|---|
| Actual Microsoft Store listing | Not yet published; waitlist form only |
| Any real customer named | None seen; the samples are a Dubai villa set and an office block in the browser sample |
| Revenue or user figures | Not stated |
| Team size or location | Only the founder is named |
| Supabase, Postgres or any vector database | Not named in the subprocessor list |
| Mobile, iPad, Mac or Linux clients | None disclosed |
| Philippine coverage | The vendor says it covers projects in all countries; no Philippine code is named and there is no Filipino locale |
| GCash / Maya / local PH payment | Not stated; checkout not opened |
| Cost estimation, BOQ, tender, bidding | "Cost take-off coming next"; no other commercial module stated |
| Project collaboration (teams) | "Coming soon" |
| Field apps, QA/QC, inspections, punchlists | Not disclosed |
| Integration with construction-management platforms (Procore, Autodesk Build, etc.) | Not disclosed |
| AutoCAD plugin or Revit add-in | Not disclosed; open via DWG/IFC |

## 12. Claims and evidence table

| Vendor claim | Where | FDG status |
|---|---|---|
| "The world's first AI for engineers" | `/` (H1) | Marketing claim; FDG does not verify |
| "Work that took one week of manual drafting can be drafted in one day" | `/` | Unverifiable from the public site; not reproduced here as a comparator |
| "Full IFC. Families and relationships preserved." | `/` | Plausible per standard IFC spec; FDG did not test |
| "Every duct, pipe, cable and member is sized by calculation" | `/` | Not verified; FDG viewed sample calculation pages but checked no calculation |
| "All local codes, wherever you build" | `/` | Not verified; public list names US, Saudi, UK |
| 200 credits on Go, 6,000 credits on Pro | `/pricing` | Verified on the Pricing page |
| "No Nova Flex AI" on Free | `/pricing` | Verified |
| "Nova Flex works on your own computer and keeps each project's AI work ... in Nova Flex cloud storage" | `/pricing`, `/enterprise` | Verified on multiple pages |
| "AI credits... reset every month and do not carry over" | `/pricing` FAQ | Verified |
| EU/UK 14-day right of withdrawal (with the digital-service carve-out) | `/legal/refund-policy` | Verified |
| "We refund only what you paid Nova Flex" for BYO keys | `/legal/refund-policy` | Verified |

No Nova Flex claim is characterized here as "false", "misleading" or "deceptive". Where FDG has not verified a claim, the row records that.

## 13. FDG positioning versus Nova Flex

Nova Flex is a **horizontal AI drafting-and-design product** that competes with the horizontal FDG Project Operations OS vision, not with one vertical kernel. The positioning matrix:

| Axis | Nova Flex | FDG direction |
|---|---|---|
| Market entry | Says it covers all countries; Dubai authority set shown; US, Saudi and UK codes named; no Filipino locale | **Philippine-first**, local authorities and codes, Filipino + Cebuano + English |
| Audience | AEC professionals in developed markets ($20-$99 USD/mo) | Philippine small contractors, barangay-level projects, LGU-driven consulting (PHP 500-800/mo target) |
| Platform | Windows app (not yet listed) and a web application; no mobile app disclosed | Mobile-first (Android primary, aligns with existing FEIS Master Plumber and FBPOIS apps), offline-first, Windows secondary |
| Codes | US (IBC, NEC, NFPA, ASCE 7, ACI, AISC, IPC), Saudi Building Code, UK drainage | NSCP, PEC, PPC, RA 9514 Fire Code, PD 1096 NBCP, BP 220, DOE/ERC/LWUA/DPWH/HLURB-DHSUD; UK/US as later options |
| Payment | Stripe; US dollars, with rupee prices for India | PHP, GCash, Maya, InstaPay, PESONet first; Stripe/USD for international |
| Professional review | A licensed engineer or architect | PRC-licensed engineer or architect; PCAB-registered contractor; LGU building officials |
| Collaboration | Single-user today; Teams "coming soon" | Multi-collaborator intelligence already in FDG via FMCIS; field workflows via FWIS |
| Field surface | None | Field work is designed or prototyped in FBPOIS and FWIS |
| Business model | BYO AI, charge for orchestration | Same hedge — charge in PHP for orchestration, allow BYO AI, allow a Free kernel-only tier |
| Life-safety discipline | AUP prohibits defeating life safety | FDG to write its own rule against defeating life safety; the FLIS-0602 and FSIS-0803/0804 release gates also apply |
| Legal posture | US LLC, Stripe MoR | FDG works through a PH entity (TBD, see §4 of the sibling blueprint) |

FDG does not need to match Nova Flex feature for feature on day one. Nova Flex says it covers all countries, so FDG must not assume it is locked out of the Philippines. FDG's possible advantage is depth: Philippine codes and authority forms, Filipino and Cebuano, Android and offline field use, local payment and local reviewers. Test that with customers before relying on it. See the paired blueprint: [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]].

## 14. Open questions for FDG

1. How large is the engineering team? The public pages name only the founder.
2. Is Nova Flex the product of a single founder plus contractors, or part of a wider organization? FDG has no answer.
3. What is the actual Microsoft Store launch date? The site gives no timestamp.
4. Who seals a set when it is issued to a client? The sample sheets and calculations leave the checked-by lines blank and mark values as not yet confirmed, so sealing appears to be left to the engineer.
5. What are Nova Flex's rate limits per plan? Not disclosed.
6. Do Nova Flex's "skills" and "rules" ship as open specifications or proprietary? The docs page uses the terms without a schema reference. Their notices name OpenCode (§8.1); whether they keep its formats is not stated.
7. Will Nova Flex enter Southeast Asia? Thai is in the locale list but Filipino and Bahasa Indonesia are not.

## 15. Legal line — 2026-12-26

- **R1 and R8 (method and terms).** Public pages only, no sign-in, low volume; the sample project and sheets were viewed as an ordinary visitor. The vendor's Terms forbid reverse engineering its instructions, skills, calculators and models, so FDG must not take apart its app, its browser sample or its tools, and must not build FDG from its code or content.
- **R3 (personal data).** No private personal data is reproduced. The company's legal name is kept because it identifies the business, and it contains a person's name. The founder and the street address are not repeated here.
- **R4 (copying).** No Nova Flex copy is reproduced verbatim at length. No drawing, IFC, calculation report or authority form has been downloaded into or reproduced in this repository. Capability lists in §6 are the vendor's own category names, which are facts, not copyrightable expression.
- **R5 (public statements about third parties).** No Nova Flex capability is characterized as a defect, failure or deception. Where FDG did not verify a claim, the record says so. Vendor hedges and vendor roadmap items are quoted or paraphrased accurately with the "vendor states" framing.
- **FDG-internal.** This record uses "public-information functional analysis", not "reverse engineering", per the FAIS-LCA-0801 §9 next-action on terminology ([[../../22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|FAIS-LCA-0801]]).

## 16. Register maintenance

- Sources: `https://novaflex.tech/` and its public pages, viewed 2026-12-26, including `/work`, `/demo/`, `/tools`, `/library` and `/blog`. Text captures of the first set of pages and a detailed catalog (every sample document title, what each calculator asks for, library counts) are kept privately on the founder's PC and are not committed to this public repository.
- Next re-check: at Microsoft Store launch, and on any change to the pricing, locale list or codes list.
- Related FDG records: [[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]], [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]], [[FEIS-CM-RSCH-0001 - Tixu Construction Manager Benchmark Extraction 2026-10-04|FEIS-CM-RSCH-0001]], [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]], [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|FEIS-QTO-RSCH-0003]], [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0004 - Arka360 Philippines Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0004]].

## 17. Corrections — 2026-12-26

Version 1.1 corrects statements published in version 1.0 on the same day: the company's state of organisation; an unverified remark about its postal address (removed); the sheet, form and calculation counts for the sample set; currency; payment methods (not checked, rather than absent); the web application; whether the vendor's Terms cover its website; the reading of the PostHog date; and an unsupported price comparison with FDG's own tools (removed). The earlier text remains in git history. Version 1.2 (same day) adds §18 and brings §2, §4 and §11 to §16 in line with it. Version 1.3 (same day) adds §8.1 from their third-party notices, which the earlier versions had missed, and widens §18 after 52 of the 75 sample documents were opened. Version 1.4 (2026-12-28) takes out the founder's name as a person and the street address, which FDG does not need.

## 18. What the public sample, sheets, tools and library show (added 2026-12-26)

Viewed as a visitor: the sample project at `/demo/` (chat and project page); the documents on `/work` (52 of the 75 opened; the other 23 are mostly further floors and distribution boards of sheets already opened); the index pages `/tools`, `/library` and `/blog`; and the calculator, library category and blog pages. The 3D model editor in the sample did not open in the browser used. This is FDG's description of what is visible, not of how it is built.

### 18.1 Workflow in the browser sample (a five-storey office)

1. One brief in plain language.
2. A design plan with a revision number and an approval, split into six work packages: architecture and structure first, then HVAC, plumbing, fire protection and electrical.
3. IFC4 models for each.
4. A clash check, with open findings listed and exported as BCF.
5. An issue for review: 61 files with a transmittal, suitability code S3 (review and comment), labelled not fully verified, with reasons.

### 18.2 Control features

- A project page holds assumptions to check (value, impact, source), questions, work packages and their state, the design basis split into given, derived and assumed, requirements, coordination, deliverables, issues, inputs and history.
- Work carries on with an assumed value; the user can answer later.
- The summary states which checks failed and which were not run.
- Each file shows its format, revision, whether it is up to date and whether it was checked (3 of 61 in the sample).
- The whole project can be exported as one backup file.

### 18.3 Documents in the Dubai villa sample

- 75 documents: 53 drawings (electrical 10, HVAC 14, plumbing 17, fire 12), 10 authority forms and letters, 12 calculations and reports.
- Each discipline opens with a general notes sheet carrying a drawing list and its design basis or method. The sheets use numbered notes with code references, legends, marks on assumed values and revision clouds. The electrical and plumbing general notes have a title block marked for the engineer's review with "drawn" and "checked" blank.
- The `/work` page says the authority forms shown are the authorities' own, filled in by Nova Flex. The electrical forms are on DEWA's layout. The water and Civil Defence applications are sheets of values to type, in their own format because, they say, no official template was found.
- Schedules and calculations also show: listed against required electrical load where they differ, notes to the designers of other disciplines, a column marking what moved in a revision, and pass or fail per room for alarm sound.
- The calculation books are 15 (HVAC), 29 (plumbing) and 21 (fire) pages, of which the site shows the first six each. The pages give a source for inputs and steps, and a limit and check mark for results. Pages are headed as proposed and not yet confirmed by the engineer, with blank prepared-by and checked-by lines.
- The two letters are drafts for the consultant's letterhead, with blank signature and stamp.

### 18.4 Free tools (38, no sign-in)

| Group | Tools |
|---|---|
| Electrical (6) | voltage drop, cable size, dwelling load, conduit fill, conduit fill chart, wire size |
| Structural (9) | beam, steel beam, LVL beam span, rebar, moment of inertia, concrete, concrete block, board foot, plywood |
| Mechanical (8) | duct size, airflow, HVAC load, heat loss, pump suction head (NPSH), sheet metal gauge, R-value, psychrometric |
| Plumbing (4) | gas pipe, water pipe, pipe volume, pipe thread |
| Fire (1) | sprinkler water demand |
| Reference (7) | wire ampacity, pipe schedule, noise criteria, water properties, air properties, steel section sizes, drill sizes |
| Civil (2) | rainfall intensity curves, rational method runoff |
| BIM (1) | IFC viewer |

The index says each calculator shows its formula, a worked example and the standard it follows, mostly US with some British and European. None of the 38 tool pages names a Philippine code. Several state what they leave out (for example, the pipe sizing tool omits fixture-unit demand and drains). Listed as coming next: drainage pipe sizing, snow and wind load, and short-circuit current.

### 18.5 Library and blog

- 3,778 library items (284 plan blocks in 5 groups and 3,494 3D parts in 19 groups), 9,609 files, free. The site credits the FreeCAD Parts Library (CC BY 3.0) for the 3D parts, and an open CAD block library (CC0, with some CC BY items) for the plan blocks.
- 22 blog posts, mostly how-to questions on drawings, sizing and file formats. FDG reads this as search-driven marketing.

What FDG may take from this, and how to improve it, is in [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]] §20.
