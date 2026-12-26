---
title: "FEIS-CM-RSCH-0003 — Nova Flex Full-Stack Engineering Agent, Public-Information Analysis and FDG Positioning"
document_id: FEIS-CM-RSCH-0003
version: 1.0
created: 2026-12-26
author: FDG — Founder-directed capture
status: Initial Baseline
classification: Public-information functional analysis (not reverse engineering)
viewed: 2026-12-26 from a Philippine location on https://novaflex.tech
pinned_commit: 5270073
---

> **Relationship.** Nova Flex (Mohammed Zaki Uddin LLC, Chicago IL) is an external, third-party, pre-launch AI engineering workspace. It is a **benchmark reference** for FDG Project Operations OS ([[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]]), FDG Construction OS, [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]], [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0004 - Arka360 Philippines Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0004]] and the FDG discipline kernels. No Nova Flex code, content, or branding is incorporated in FDG.

> **Legal-line discipline.** This record is a public-information functional analysis. FDG did not download the app (not yet in the Microsoft Store), did not create an account, did not open private areas, did not test the app, did not probe for security, and did not copy Nova Flex drawings, forms or copy. Access was limited to public marketing, documentation and legal pages, honoring the site's `/robots.txt` (ClaudeBot and the catch-all `*` are both explicitly allowed at `/`, user and API areas are disallowed and were not touched) and the site's `agent:instructions` meta tag advising use of its `/.well-known/search` endpoint. Observation period: 2026-12-26. See [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] for R1 (method and terms), R3 (personal data), R4 (copying), R5 (public statements about third parties) and R8 (contract and terms).

## 1. One-liner and viewed state

Nova Flex positions itself (vendor wording, viewed 2026-12-26): "The world's first AI for engineers." It is an AI drafting and design workspace for buildings and site engineering, designed to take a brief or an architect's IFC/DWG/DXF and issue drawings, calculations, schedules and authority forms for a licensed engineer to review and sign. The vendor explicitly disclaims that it is itself an engineering firm.

FDG makes no judgment on the "world's first" claim; several AI AEC entrants exist, each defining "AI for engineers" differently. The claim is recorded here as the vendor's own.

## 2. Access path and compliance

- **Access path that worked:** plain HTTPS GET of public pages with a standard client identifying as `ClaudeBot/1.0 (+https://claude.com; FDG benchmark research, public pages only, compliant with /robots.txt)`. HTTP 200 on every public page fetched. One-second spacing was not needed because the total request volume was under 40, within a browser-session rate.
- **`/robots.txt` (dated 2026-12-04 by the vendor):** names ClaudeBot and most known AI crawlers at `Allow: /`. Disallows `/s/`, `/share/`, `/workspace/`, `/auth/`, `/account/`, `/device/`, `/api/`, `/zen/`, `/stripe/`. FDG touched none of those paths.
- **`agent:instructions` meta on the home page:** "Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages. Results are returned in Markdown." Endpoint: `https://novaflex.tech/.well-known/search?q={query}`. FDG used it for the legal pages.
- **Terms of use and AUP review:** the AUP (viewed 2026-12-26) governs use of the Nova Flex Service (gateway, console, app, cloud storage); it does not forbid reading the public marketing site. Nothing in the AUP prohibits the kind of access this record used.
- **Not performed:** account creation, download attempt, app install, workspace use, API probing, security scanning, screenshot capture of drawings, saving of vendor artwork or their authority-form rendering.

## 3. Legal entity, registered details and contact

| Item | Observed value | Source |
|---|---|---|
| Legal entity | Nova Flex (Mohammed Zaki Uddin LLC) | `/legal/privacy-policy` footer |
| Mailing address | 680 North Lake Shore Drive, Suite 110-2003, Chicago, IL 60611, United States | same |
| Founder and CEO | Mohammed Zaki Uddin | `/about` |
| Primary contact | `contact@novaflex.tech` | `/about`, `/legal/*` |
| Social channels | Instagram, Facebook, LinkedIn, YouTube (names only, not profile IDs recorded) | `/about` footer |
| Merchant of record | Stripe, Inc. and Stripe Payments Europe, Ltd. | `/legal/subprocessors` |

FDG did not independently verify the LLC filing status or officers. Suite 110-2003 at that Chicago address is a known shared business-services address and should be treated as a registered-agent or virtual office, not a working studio, unless the vendor confirms otherwise.

## 4. Product state and availability

| Item | Observed state |
|---|---|
| Launch state | **Pre-launch on the Microsoft Store.** `/download` reads "Coming to the Microsoft Store" with an "Email me the link" waitlist; no distributable binary is offered on the website. |
| Supported OS | Windows 10 and Windows 11, 64-bit, graphics card not required |
| Supported OS not listed | macOS, Linux, iPadOS, Android, iOS, Web / browser-based app |
| Mobile / field surface | None disclosed |
| Distribution channel | Microsoft Store only, planned |
| Locales | 18: English, Chinese (zh, zht), Korean, German, Spanish, French, Italian, Danish, Japanese, Polish, Russian, Ukrainian, Arabic, Norwegian, Brazilian Portuguese, Thai, Turkish. **No Filipino (fil, tl), no Bahasa Indonesia, no Vietnamese, no Malay.** |
| Public pages in sitemap | 83 English-only canonical pages (185 total with locale mirrors): 7 core, 38 free calculators + 13 AWG sub-pages, 22 CAD library pages, 19 docs pages, 23 blog posts, 9 legal pages. |
| First market signal | Dubai (DEWA, Dubai Municipality, Dubai Civil Defence authority forms) is the only country-specific authority set presented on the Work page. |

Interpretation (FDG, dated): on 2026-12-26 Nova Flex is best described as a public marketing and documentation presence with a product in late development, visible via the "Try the app in your browser" sample on the home page, awaiting Microsoft Store approval or release. Public analytics (PostHog) begin only on 2027-01-22 per the subprocessor list.

## 5. Pricing, plans and billing

| Plan | Price | Projects | Storage | AI credits / month | Model routing | Status |
|---|---|---|---|---|---|---|
| Free | $0 | — | — | 0 | — | Available |
| Go | $20/mo (first month $1 with code `NEW1000`) | 5 | 20 GB | 200 | BYO Google AI Ultra, ChatGPT, Claude Code or GitHub Copilot, or AI key, or Nova Flex credits | Available |
| Pro | $99/mo | Unlimited | 100 GB | 6,000 | Same as Go | Available |
| Teams | Not stated | Shared workspaces, seat management, one invoice | — | — | — | Coming soon |
| Enterprise | Not stated | — | — | **No token charge if the firm has its own LLM gateway**; custom quote | SSO, private model routing, custom standards libraries, signed agreement | Coming soon |

Billing details:

- Currency: USD only. Stripe (Managed Payments) handles tax at checkout.
- Payment methods: cards, wallets, local methods Stripe supports. **No GCash, no Maya, no PayMaya, no PESONet, no InstaPay, no InstaPay QRPh.** For Philippine SMEs, this materially raises the friction of paid use.
- Cancellation: month to month, cancel anytime.
- Refunds (per `/legal/refund-policy`): used credits non-refundable; unused plan credits and top-ups refundable if not satisfied, on email request; EU/UK 14-day right of withdrawal applies, with the "started service" carve-out; Microsoft Store purchases are refunded through the Store.
- Credits: plan credits reset monthly and do not roll over; top-ups do not expire while the account is open; plan credits are consumed before top-ups; deleting the account forfeits remaining credits.

At the Philippine peso exchange rate on 2026-12-26 (approximate), $20/mo ≈ PHP 1,100/mo and $99/mo ≈ PHP 5,400/mo. For comparison, Grand Summit POR and FEIS Master Plumber sit at PHP 0 to PHP 200/mo for the target segment.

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
| HVAC | 13 (H-001 → H-502) | — | 1 heat-load report, 15 pp |
| Plumbing and drainage | 16 (P-001 → P-502) | 5 (DEWA water app, LPG letter, plumbing book 29 pp, hot-water calc, water-demand calc) | — |
| Fire | 12 (F-001 → F-502) | 4 (Civil Defence app, scope letter, fire-alarm submittal 2 pp) | 1 calc book 21 pp |
| **Total** | **51** | **15** | **7 books / calcs** |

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

Public analytics are not yet live. This limits what the vendor can claim about product traction as of 2026-12-26.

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

1. BYO AI subscription is a material cost hedge — the user pays the model provider directly; Nova Flex charges for orchestration only.
2. Single-model architecture (project lead + discipline specialists) with extensible skills, rules, plugins and connections is close to the open Claude Agent SDK pattern.
3. Local-first file posture with cloud sync for AI work only is a privacy-forward posture.
4. Life-safety AUP clauses are stronger than typical AEC SaaS language and align with [[../../13_FDG_Legal_Intelligence_System/10_Legal_Risk_Intelligence/FLIS-1002 - Collaborator Legal Red Lines and Escalation Standard|FLIS-1002]] R5.
5. The `agent:instructions` meta tag and the markdown search endpoint are designed for agent clients, not web visitors; this is forward-looking SEO and explains why a lot of ranked content exists on the public site.

## 11. What FDG did not observe or verify

| Area | State on 2026-12-26 |
|---|---|
| Actual Microsoft Store listing | Not yet published; waitlist form only |
| Any real customer named | None on `/work`; only the Dubai villa sample set |
| Revenue or user figures | Not stated |
| Team size or location | Only the founder is named (Mohammed Zaki Uddin, Chicago IL) |
| Supabase, Postgres or any vector database | Not named in the subprocessor list |
| Mobile, iPad, Mac, Linux or Web clients | Not disclosed as planned |
| Philippine coverage | Not disclosed; not in locale list; not in the stated codes list |
| GCash / Maya / local PH payment | Not supported (Stripe only) |
| Cost estimation, BOQ, tender, bidding | "Cost take-off coming next"; no other commercial module stated |
| Project collaboration (teams) | "Coming soon" |
| Field apps, QA/QC, inspections, punchlists | Not disclosed |
| Integration with construction-management platforms (Procore, Autodesk Build, etc.) | Not disclosed |
| AutoCAD plugin or Revit add-in | Not disclosed; open via DWG/IFC |
| Fourth, fifth projects beyond the sample villa | Not shown |

## 12. Claims and evidence table

| Vendor claim | Where | FDG status |
|---|---|---|
| "The world's first AI for engineers" | `/` (H1) | Marketing claim; FDG does not verify |
| "Work that took one week of manual drafting can be drafted in one day" | `/` | Unverifiable from the public site; not reproduced here as a comparator |
| "Full IFC. Families and relationships preserved." | `/` | Plausible per standard IFC spec; FDG did not test |
| "Every duct, pipe, cable and member is sized by calculation" | `/` | Not verified; the Dubai set names calc books but FDG did not read inside |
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
| Market entry | Dubai + US codes; EN-first; 18 locales, no Filipino | **Philippine-first**, local authorities and codes, Filipino + Cebuano + English |
| Audience | AEC professionals in developed markets ($20-$99 USD/mo) | Philippine small contractors, barangay-level projects, LGU-driven consulting (PHP 500-800/mo target) |
| Platform | Windows-only, Microsoft Store, no mobile, no web | Mobile-first (Android primary, aligns with existing FEIS Master Plumber and FBPOIS apps), offline-first, Windows secondary |
| Codes | US (IBC, NEC, NFPA, ASCE 7, ACI, AISC, IPC), Saudi Building Code, UK drainage | NSCP, PEC, PPC, RA 9514 Fire Code, PD 1096 NBCP, BP 220, DOE/ERC/LWUA/DPWH/HLURB-DHSUD; UK/US as later options |
| Payment | Stripe USD only | PHP, GCash, Maya, InstaPay, PESONet first; Stripe/USD for international |
| Professional review | US-licensed engineer or architect | PRC-licensed engineer or architect; PCAB-registered contractor; LGU building officials |
| Collaboration | Single-user today; Teams "coming soon" | Multi-collaborator intelligence already in FDG via FMCIS; field workflows via FWIS |
| Field surface | None | FBPOIS and FWIS are already field-first in FDG |
| Business model | BYO AI, charge for orchestration | Same hedge — charge in PHP for orchestration, allow BYO AI, allow a Free kernel-only tier |
| Life-safety discipline | AUP prohibits defeating life safety | FLIS-1002 R5 + FLIS-0602 release gate + FSIS-0803/0804 go further |
| Legal posture | US LLC, Stripe MoR | FDG works through a PH entity (TBD, see §4 of the sibling blueprint) |

FDG does not need to match Nova Flex feature-for-feature on day one. The complete horizontal design is the long-arc target; the first paying customer in the Philippines is a vertical slice that Nova Flex cannot serve today for structural reasons (no PH locale, no PH codes, no GCash, no mobile). That slice is the subject of the paired blueprint: [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]].

## 14. Open questions for FDG

1. Is Mohammed Zaki Uddin LLC a single-member LLC or does it have engineering staff behind the one named founder? Public pages do not say. This is not a judgment but a signal about team scale.
2. Is Nova Flex the product of a single founder plus contractors, or part of a wider organization? FDG has no answer.
3. What is the actual Microsoft Store launch date? The site gives no timestamp.
4. Does the Dubai set carry a licensed professional's seal when actually issued to a client, or is the "Issued for the engineer's review" line the final state? Vendor language suggests the engineer completes the final step.
5. What are Nova Flex's rate limits per plan? Not disclosed.
6. Do Nova Flex's "skills" and "rules" ship as open specifications or proprietary? The docs page uses the terms without a schema reference.
7. Will Nova Flex enter Southeast Asia? Thai is in the locale list but Filipino and Bahasa Indonesia are not.

## 15. Legal line — 2026-12-26

- **R1 (method and terms).** `/robots.txt` explicitly allows ClaudeBot and the catch-all group; the site's `agent:instructions` meta promotes agent use of its own search endpoint; the AUP governs use of the Service, not public-site reading. FDG stayed on public paths and used no automation that the ToS forbids.
- **R3 (personal data).** No private personal data is reproduced. The founder's name, the LLC name, the Chicago mailing address and the `contact@novaflex.tech` address are public legal filings on the vendor's own site.
- **R4 (copying).** No Nova Flex copy is reproduced verbatim at length. No drawing, IFC, calculation report, or authority form has been downloaded or reproduced. Capability lists in §6 are the vendor's own category names, which are facts, not copyrightable expression.
- **R5 (public statements about third parties).** No Nova Flex capability is characterized as a defect, failure or deception. Where FDG did not verify a claim, the record says so. Vendor hedges and vendor roadmap items are quoted or paraphrased accurately with the "vendor states" framing.
- **R8 (contract and terms).** The AUP's "no reverse engineering" clause applies to the Service (the software, gateway, instructions, skills, calculators and models), none of which this record touches. Public-information analysis of the website is not Service use.
- **FDG-internal.** This record uses "public-information functional analysis", not "reverse engineering", per the FAIS-LCA-0801 §9 next-action on terminology ([[../../22_FDG_Audit_Intelligence_System/08_Legal_and_Compliance_Audit/FAIS-LCA-0801 - Legal-Line Sweep of FDG Intelligence and Change Register 2026-12-20|FAIS-LCA-0801]]).

## 16. Register maintenance

- Sources of truth: `https://novaflex.tech/` and its linked public pages, viewed 2026-12-26. Raw captures held in the session scratch under `.../scratchpad/novaflex/`. No raw capture is committed to the public repository.
- Next re-check: at Microsoft Store launch, and on any change to the pricing, locale list or codes list.
- Related FDG records: [[FEIS-CM-0902 - FDG Project Operations OS Complete Detailed Blueprint|FEIS-CM-0902]], [[FEIS-CM-0903 - Philippine-First AI Engineering Agent Positioning and Build Plan 2026-12-26|FEIS-CM-0903]], [[FEIS-CM-RSCH-0001 - Tixu Construction Manager Benchmark Extraction 2026-10-04|FEIS-CM-RSCH-0001]], [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0002 - PlanSwift Benchmark and Evidence Register|FEIS-QTO-RSCH-0002]], [[../07_QTO_and_Drawing_Measurement_Intelligence/FEIS-QTO-RSCH-0003 - Bluebeam Revu Benchmark and Evidence Register|FEIS-QTO-RSCH-0003]], [[../04_Solar_Energy_Intelligence/FEIS-SOLAR-0004 - Arka360 Philippines Benchmark and Incremental Enhancement Register|FEIS-SOLAR-0004]].
